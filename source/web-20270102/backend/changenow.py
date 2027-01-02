#!/usr/bin/env python3
"""ChangeNOW partner API; exchange order creation, no custody."""
import os, re, json, time, threading, http.server, urllib.request, urllib.parse, urllib.error, hashlib, hmac
from decimal import Decimal
from pathlib import Path
from datetime import datetime,timezone
p=Path(os.environ['CREDENTIALS_DIRECTORY'])/'api.env'
line=p.read_text().strip()
assert line.startswith('CHANGENOW_API_KEY=')
KEY=line.split('=',1)[1]
assert re.fullmatch(r'[A-Za-z0-9_-]{20,200}',KEY)
BASE='https://api.changenow.io'
MAX=4_000_000
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw): return None
opener=urllib.request.build_opener(NoRedirect())
def upstream(route,params=None,body=None):
 req=urllib.request.Request(BASE+route+('?' + urllib.parse.urlencode(params) if params else ''),data=json.dumps(body).encode() if body is not None else None,headers={'x-changenow-api-key':KEY,'Accept':'application/json','Content-Type':'application/json','User-Agent':'TPA-Wallet-Partner/1.0'})
 with opener.open(req,timeout=11) as resp:
  if resp.status!=200:raise ValueError('upstream')
  raw=resp.read(MAX+1)
  if len(raw)>MAX:raise ValueError('size')
  return json.loads(raw,parse_float=Decimal)
def token(s):return isinstance(s,str) and re.fullmatch(r'[a-z0-9._-]{1,32}',s)
lock=threading.Lock(); cached=None; cached_until=0
def assets():
 global cached,cached_until
 with lock:
  if cached is not None and time.monotonic()<cached_until:return cached
  items=upstream('/v2/exchange/currencies',{'active':'true','flow':'standard'})
  if not isinstance(items,list) or len(items)>5000:raise ValueError('catalog')
  out={}
  for a in items:
   if not isinstance(a,dict) or a.get('isFiat') is not False:continue
   t,n=a.get('ticker'),a.get('network')
   if not token(t) or not token(n):continue
   if not isinstance(a.get('name'),str):continue
   if not (a.get('buy') is True or a.get('sell') is True):continue
   out[(t,n)]={'ticker':t,'network':n,'name':a['name'][:100],'buy':a.get('buy') is True,'sell':a.get('sell') is True,'extraIdSupported':a.get('isExtraIdSupported') is True,'legacyTicker':a.get('legacyTicker') if token(a.get('legacyTicker')) else t,'direct':True,'tokenContract':a.get('tokenContract') if isinstance(a.get('tokenContract'),str) and len(a['tokenContract'])<=256 else None}
  if not out:raise ValueError('catalog empty')
  cached=out;cached_until=time.monotonic()+60;return out

def address_shape(n,a):
 if not isinstance(a,str) or not re.fullmatch(r'[A-Za-z0-9:._+/-]{8,256}',a):return False
 if re.fullmatch(r'0x0+',a,re.I):return False
 if n in ('eth','bsc'):return bool(re.fullmatch(r'0x[0-9a-fA-F]{40}',a)) and int(a[2:],16)!=0
 if n=='btc':return bool(re.fullmatch(r'(?:bc1[ac-hj-np-z02-9]{11,87}|[13][1-9A-HJ-NP-Za-km-z]{25,34})',a,re.I))
 if n=='sol':return bool(re.fullmatch(r'[1-9A-HJ-NP-Za-km-z]{32,44}',a)) and a!='11111111111111111111111111111111'
 return True  # Exact network address validation is delegated to the provider below.
def match(n,a,b):
 if not isinstance(a,str) or not isinstance(b,str):return False
 if re.fullmatch(r'0x[0-9a-fA-F]{40}',a) and re.fullmatch(r'0x[0-9a-fA-F]{40}',b):return a.lower()==b.lower()
 if n=='btc' and a.lower().startswith('bc1'):return a.lower()==b.lower()
 return a==b
def extra(v):
 if v is None or v=='':return ''
 if isinstance(v,int) and not isinstance(v,bool):v=str(v)
 if not isinstance(v,str) or not re.fullmatch(r'[ -~]{1,128}',v) or v!=v.strip():raise ValueError('memo')
 return v
def user_extra(pair,v,cat):
 v=extra(v)
 if v and not cat[pair]['extraIdSupported']:raise ValueError('memo not supported')
 if v and pair[1]=='xrp' and (not re.fullmatch(r'[0-9]{1,10}',v) or int(v)>4294967295):raise ValueError('XRP destination tag')
 return v
def checked_address(pair,addr,cat):
 if not address_shape(pair[1],addr):raise ValueError('address')
 j=upstream('/v2/validate/address',{'currency':cat[pair]['legacyTicker'],'network':pair[1],'address':addr})
 if not isinstance(j,dict) or j.get('result') is not True:raise ValueError('address cannot be validated by provider')
def order_token(oid):
 return hmac.new(KEY.encode(),('TPA-status-v2:'+oid).encode(),hashlib.sha256).hexdigest()
def valid_id(s):return isinstance(s,str) and bool(re.fullmatch(r'[A-Za-z0-9_-]{8,80}',s))
def create_order(data):
 required={'from','fromNetwork','to','toNetwork','amount','address','refundAddress','terms','nonce'}
 if not isinstance(data,dict) or not required<=set(data) or set(data)-required-{'extraId','refundExtraId'} or data['terms'] is not True:raise ValueError('parameters')
 a=(data['from'],data['fromNetwork']);b=(data['to'],data['toNetwork'])
 if not all(token(x) for x in (*a,*b)) or a==b:raise ValueError('pair')
 q={k:data[k] for k in ('from','fromNetwork','to','toNetwork','amount')}
 cat=assets()
 if a not in cat or b not in cat or not cat[a]['sell'] or not cat[b]['buy']:raise ValueError('pair unavailable')
 if not isinstance(data['amount'],str):raise ValueError('amount')
 e=user_extra(b,data.get('extraId',''),cat);re=user_extra(a,data.get('refundExtraId',''),cat)
 checked_address(b,data['address'],cat);checked_address(a,data['refundAddress'],cat)
 quote(q)
 body={'fromCurrency':a[0],'fromNetwork':a[1],'toCurrency':b[0],'toNetwork':b[1],'fromAmount':data['amount'],'address':data['address'],'refundAddress':data['refundAddress'],'extraId':e,'refundExtraId':re,'flow':'standard','type':'direct'}
 j=upstream('/v2/exchange',body=body)
 if not isinstance(j,dict) or (j.get('fromCurrency'),j.get('fromNetwork'))!=a or (j.get('toCurrency'),j.get('toNetwork'))!=b or j.get('flow')!='standard' or j.get('type')!='direct':raise RuntimeError('provider mismatch')
 oid=j.get('id');dep=j.get('payinAddress')
 try: dep_extra=extra(j.get('payinExtraId'));got_extra=extra(j.get('payoutExtraId'));got_refund=extra(j.get('refundExtraId'))
 except ValueError:raise RuntimeError('provider memo mismatch')
 if not valid_id(oid) or not address_shape(a[1],dep) or not match(b[1],j.get('payoutAddress'),data['address']) or not match(a[1],j.get('refundAddress'),data['refundAddress']) or got_extra!=e or got_refund!=re or Decimal(decimal(j.get('fromAmount')))!=Decimal(data['amount']):raise RuntimeError('provider mismatch')
 return {'id':oid,'statusToken':order_token(oid),'from':a[0],'fromNetwork':a[1],'to':b[0],'toNetwork':b[1],'amount':decimal(j['fromAmount']),'estimatedAmount':decimal(j['toAmount']),'depositAddress':dep,'depositExtraId':dep_extra,'payoutAddress':data['address'],'payoutExtraId':e,'refundAddress':data['refundAddress'],'refundExtraId':re,'status':'waiting','source':'ChangeNOW','createdAt':datetime.now(timezone.utc).isoformat()}
orders_lock=threading.Lock(); orders={}
def create_once(data):
 if not isinstance(data,dict) or not isinstance(data.get('nonce'),str) or not re.fullmatch(r'[a-f0-9-]{36}',data['nonce']):raise ValueError('nonce')
 nonce=data['nonce'];fingerprint=hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
 with orders_lock:
  now=time.monotonic()
  for k in list(orders):
   if now-orders[k][0]>86400:orders.pop(k,None)
  if nonce in orders:
   _,f,o=orders[nonce]
   if f!=fingerprint or o is None:raise RuntimeError('already submitted')
   return o
  if len(orders)>=2000:raise RuntimeError('busy')
  orders[nonce]=(now,fingerprint,None)
 try:o=create_order(data)
 except ValueError:
  with orders_lock:orders.pop(nonce,None)
  raise
 with orders_lock:orders[nonce]=(now,fingerprint,o)
 return o
def status(q):
 if set(q)!={'id','token'} or not valid_id(q['id']) or not hmac.compare_digest(order_token(q['id']),q['token']):raise ValueError('status')
 j=upstream('/v2/exchange/by-id',{'id':q['id']})
 if not isinstance(j,dict) or j.get('id')!=q['id'] or not isinstance(j.get('status'),str):raise ValueError('status')
 return {'id':q['id'],'status':j['status'][:40],'source':'ChangeNOW','updatedAt':datetime.now(timezone.utc).isoformat(),'from':j.get('fromCurrency'),'fromNetwork':j.get('fromNetwork'),'depositAddress':j.get('payinAddress'),'amount':decimal(j['expectedAmountFrom']),'depositMemo':bool(extra(j.get('payinExtraId'))),'depositExtraId':extra(j.get('payinExtraId'))}

def decimal(v):
 if isinstance(v,bool) or not isinstance(v,(str,int,Decimal)):raise ValueError('invalid numerical result')
 d=Decimal(v)
 if not d.is_finite() or d<=0 or d>Decimal('1e25'):raise ValueError('invalid numerical result')
 return format(d,'f')
def quote(q):
 if set(q)!={'from','fromNetwork','to','toNetwork','amount'}:raise ValueError('parameters')
 a,b=(q['from'],q['fromNetwork']),(q['to'],q['toNetwork'])
 if not all(token(t) for t in (*a,*b)) or a==b:raise ValueError('pairs')
 s=q['amount']
 if not re.fullmatch(r'(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,18})?',s) or Decimal(s)<=0:raise ValueError('amount')
 cat=assets()
 if a not in cat or b not in cat or not cat[a]['sell'] or not cat[b]['buy']:raise ValueError('unavailable pair')
 j=upstream('/v2/exchange/estimated-amount',{'fromCurrency':a[0],'fromNetwork':a[1],'toCurrency':b[0],'toNetwork':b[1],'fromAmount':s,'flow':'standard','type':'direct'})
 if not isinstance(j,dict) or (j.get('fromCurrency'),j.get('fromNetwork'))!=a or (j.get('toCurrency'),j.get('toNetwork'))!=b or j.get('flow')!='standard' or j.get('type')!='direct':raise ValueError('unexpected quote')
 received=decimal(j.get('toAmount'))
 if Decimal(decimal(j.get('fromAmount')))!=Decimal(s):raise ValueError('amount changed')
 return {'from':a[0],'fromNetwork':a[1],'to':b[0],'toNetwork':b[1],'amount':s,'estimatedAmount':received,'source':'ChangeNOW','flow':'standard','indicative':True,'executable':False,'observedAt':datetime.now(timezone.utc).isoformat()}
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def setup(self):super().setup();self.connection.settimeout(12)
 def reply(self,status,obj):
  body=json.dumps(obj,ensure_ascii=True,separators=(',',':')).encode()
  self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  try:
   if len(self.path)>450:raise ValueError('length')
   p=urllib.parse.urlsplit(self.path)
   q=urllib.parse.parse_qs(p.query,strict_parsing=True,max_num_fields=5)
   if any(len(v)!=1 for v in q.values()):raise ValueError('duplicate')
   q={k:v[0] for k,v in q.items()}
   if p.path=='/api/changenow/assets' and not q:
    body={'assets':list(assets().values()),'source':'ChangeNOW','readOnly':True}
   elif p.path=='/api/changenow/quote':body=quote(q)
   elif p.path=='/api/changenow/status':body=status(q)
   else:return self.reply(404,{'error':'Not found'})
   return self.reply(200,body)
  except urllib.error.HTTPError as e:
   return self.reply(422 if e.code in (400,422) else 503,{'error':'Provider quote unavailable for this amount or pair.'})
  except ValueError:return self.reply(400,{'error':'Invalid or unavailable request.'})
  except Exception:return self.reply(503,{'error':'Provider unavailable. No estimated amount substituted.'})
 def do_POST(self):
  if self.path!='/api/changenow/order':return self.reply(405,{'error':'Method not allowed'})
  if self.headers.get('Origin')!='https://tpachain.com' or self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.reply(403,{'error':'Invalid origin'})
  try:
   length=int(self.headers.get('Content-Length','0'))
   if not 1<=length<=2048 or self.headers.get('Transfer-Encoding'):raise ValueError('length')
   data=json.loads(self.rfile.read(length))
   out=create_once(data)
   return self.reply(200,out)
  except ValueError:return self.reply(400,{'error':'Check asset, network, amount and both wallet addresses.'})
  except urllib.error.HTTPError as e:return self.reply(422 if e.code in (400,422) else 503,{'error':'Exchange provider did not confirm the order. Do not deposit or retry blindly.'})
  except Exception:return self.reply(503,{'error':'Order outcome unavailable. Do not send funds or repeat the request until support verifies it.'})
 def rejected(self):return self.reply(405,{'error':'Method not allowed'})
 do_PUT=do_DELETE=do_PATCH=do_OPTIONS=do_HEAD=rejected
class Server(http.server.ThreadingHTTPServer):
 daemon_threads=True;slots=threading.BoundedSemaphore(8)
 def process_request(self,req,addr):
  if not self.slots.acquire(False):req.close();return
  try:super().process_request(req,addr)
  except BaseException:self.slots.release();raise
 def process_request_thread(self,*a):
  try:super().process_request_thread(*a)
  finally:self.slots.release()
if __name__=='__main__':Server(('127.0.0.1',3229),Handler).serve_forever()
