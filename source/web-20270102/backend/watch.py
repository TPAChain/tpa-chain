#!/usr/bin/env python3
"""Read-only public-address and market-data service. No keys, orders or transaction submission."""
import hashlib, http.server, json, re, threading, time, urllib.parse, urllib.request
from decimal import Decimal, InvalidOperation
from datetime import datetime, timezone

PORT=3228
BTC='https://blockstream.info/api'
ETH='https://ethereum-rpc.publicnode.com'
SOL='https://api.mainnet-beta.solana.com'
TICKER='https://api.kraken.com/0/public/Ticker?pair=XBTUSD,ETHUSD,SOLUSD,USDCUSD,USDTUSD'
ASSETS={'BTC':('bitcoin',8,None),'ETH':('ethereum',18,None),'SOL':('solana',9,None),
 'USDC':('ethereum',6,'0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48'),
 'USDT':('ethereum',6,'0xdac17f958d2ee523a2206206994597c13d831ec7')}
B58='123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
B32='qpzry9x8gf2tvdw0s3jn54khce6mua7l'
MAX=2_000_000
class NoRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a,**kw): return None
opener=urllib.request.build_opener(NoRedirect())
def now(): return datetime.now(timezone.utc).isoformat()
def need(val):
 if not val: raise ValueError('Invalid upstream response')
def b58(s):
 if not s or any(c not in B58 for c in s): raise ValueError('Invalid address')
 n=0
 for c in s: n=n*58+B58.index(c)
 return bytes(len(s)-len(s.lstrip('1')))+n.to_bytes((n.bit_length()+7)//8,'big')
def btc_valid(s):
 if s.lower().startswith('bc1'):
  if s not in (s.lower(),s.upper()) or not 14<=len(s)<=90: return False
  s=s.lower(); a=s[3:]
  if any(c not in B32 for c in a) or len(a)<7:return False
  vals=[B32.index(c) for c in a]
  chk=1
  for v in [3,3,0,2,3]+vals: # hrp expansion for bc
   top=chk>>25;chk=(chk&0x1ffffff)<<5^v
   for i,g in enumerate((0x3b6a57b2,0x26508e6d,0x1ea119fa,0x3d4233dd,0x2a1462b3)):
    if top>>i&1:chk^=g
  version=vals[0]
  if version>16 or chk!=(1 if version==0 else 0x2bc830a3):return False
  bits=0;acc=0;out=[]
  for v in vals[1:-6]:
   acc=(acc<<5)|v;bits+=5
   if bits>=8:bits-=8;out.append((acc>>bits)&255)
  if bits>=5 or ((acc<<(8-bits))&255):return False
  return len(out) in (20,32) if version==0 else 2<=len(out)<=40
 if not 26<=len(s)<=35:return False
 raw=b58(s)
 return len(raw)==25 and raw[0] in (0,5) and hashlib.sha256(hashlib.sha256(raw[:-4]).digest()).digest()[:4]==raw[-4:]
def validate(asset,address):
 if asset not in ASSETS or not isinstance(address,str) or not 1<=len(address)<=90:raise ValueError('Unsupported asset or address')
 network=ASSETS[asset][0]
 try:
  if network=='bitcoin':
   if not btc_valid(address):raise ValueError()
   return address.lower() if address.lower().startswith('bc1') else address
  if network=='ethereum' and re.fullmatch(r'0x[0-9a-fA-F]{40}',address):return address.lower()
  if network=='solana' and 32<=len(address)<=44 and len(b58(address))==32:return address
 except ValueError:pass
 raise ValueError('Invalid public address for selected mainnet')
def request(url,body=None):
 req=urllib.request.Request(url,headers={'Accept':'application/json','Content-Type':'application/json','User-Agent':'TPA-Wallet-Watch/1.0'},data=json.dumps(body).encode() if body is not None else None)
 with opener.open(req,timeout=5) as r:
  if r.status!=200:raise ValueError('Upstream unavailable')
  raw=r.read(MAX+1);need(len(raw)<=MAX)
  return json.loads(raw)
def rpc(url,method,params):
 # Hard allowlist, not an open RPC relay.
 need((url==ETH and method in ('eth_chainId','eth_getBalance','eth_call')) or (url==SOL and method in ('getGenesisHash','getBalance','getSignaturesForAddress','getLatestBlockhash')))
 j=request(url,{'jsonrpc':'2.0','id':1,'method':method,'params':params})
 need(isinstance(j,dict) and j.get('id')==1 and j.get('jsonrpc')=='2.0' and 'result' in j and 'error' not in j)
 return j['result']
def uint(v,maxv=2**256-1):
 need(type(v)==int and 0<=v<=maxv);return v
def hexuint(v):
 need(isinstance(v,str) and re.fullmatch(r'0x[0-9a-fA-F]{1,64}',v));return int(v,16)
def balance(asset,address):
 network,dec,contract=ASSETS[asset]; address=validate(asset,address); extra={}
 if network=='bitcoin':
  j=request(BTC+'/address/'+address);need(j.get('address')==address); s=j['chain_stats']
  amount=uint(s['funded_txo_sum'])-uint(s['spent_txo_sum']);need(amount>=0)
  extra={'confirmedTransactionCount':uint(s['tx_count'])}
  source='Blockstream Esplora';status='confirmed on-chain (reorg possible)'
 elif network=='ethereum':
  need(rpc(ETH,'eth_chainId',[])=='0x1')
  if contract:
   amount=hexuint(rpc(ETH,'eth_call',[{'to':contract,'data':'0x70a08231'+address[2:].rjust(64,'0')},'finalized']))
  else:amount=hexuint(rpc(ETH,'eth_getBalance',[address,'finalized']))
  source='PublicNode Ethereum';status='finalized block';extra={'contract':contract} if contract else {}
 else:
  need(rpc(SOL,'getGenesisHash',[])=='5eykt4UsFv8P8NJdTREpY1vzqKqZKvdpKuc147dw2N9d')
  j=rpc(SOL,'getBalance',[address,{'commitment':'finalized'}]);amount=uint(j['value'],2**64-1)
  source='Solana public mainnet RPC';status='finalized slot';extra={'slot':uint(j['context']['slot'])}
 return {'asset':asset,'network':network,'address':address,'units':str(amount),'decimals':dec,'source':source,'status':status,'observedAt':now(),'readOnly':True,**extra}
def history(asset,address):
 address=validate(asset,address);network=ASSETS[asset][0]
 if network=='bitcoin':
  data=request(BTC+'/address/'+address+'/txs/chain');need(isinstance(data,list)); rows=[]
  for row in data[:10]:
   tx=row['txid'];need(re.fullmatch('[a-f0-9]{64}',tx))
   status=row['status'];need(status['confirmed'] is True)
   rows.append({'id':tx,'height':uint(status['block_height']),'status':'confirmed'})
  source='Blockstream Esplora'
 elif network=='solana':
  need(rpc(SOL,'getGenesisHash',[])=='5eykt4UsFv8P8NJdTREpY1vzqKqZKvdpKuc147dw2N9d')
  data=rpc(SOL,'getSignaturesForAddress',[address,{'limit':10,'commitment':'finalized'}]);need(isinstance(data,list));rows=[]
  for row in data[:10]:
   tx=row['signature'];need(isinstance(tx,str) and 64<=len(tx)<=90 and len(b58(tx))==64)
   rows.append({'id':tx,'height':uint(row['slot']),'status':'finalized' if row['err'] is None else 'failed'})
  source='Solana public mainnet RPC'
 else:raise ValueError('Ethereum history requires an indexed data provider')
 return {'network':network,'address':address,'source':source,'items':rows,'limit':10,'observedAt':now(),'readOnly':True}
KEYS={'BTC':('XXBTZUSD','XBTUSD'),'ETH':('XETHZUSD','ETHUSD'),'SOL':('SOLUSD',),'USDC':('USDCUSD','USDCZUSD'),'USDT':('USDTZUSD','USDTUSD')}
lock=threading.Lock();cache=None;cache_at=0
def price(v):
 need(isinstance(v,str) and re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,16})?',v))
 n=Decimal(v);need(n>0);return n
def market():
 global cache,cache_at
 with lock:
  if cache is not None and time.monotonic()-cache_at<25:return cache
  j=request(TICKER);need(j['error']==[]);out={}
  for asset,keys in KEYS.items():
   row=next((j['result'][k] for k in keys if k in j['result']),None);need(row is not None)
   b,a=price(row['b'][0]),price(row['a'][0]);need(a>=b)
   out[asset]={'bid':format(b,'f'),'ask':format(a,'f')}
  cache={'currency':'USD','prices':out,'source':'Kraken public spot ticker','observedAt':now(),'executable':False,'readOnly':True}
  cache_at=time.monotonic();return cache
def sol_blockhash():
 need(rpc(SOL,'getGenesisHash',[])=='5eykt4UsFv8P8NJdTREpY1vzqKqZKvdpKuc147dw2N9d')
 val=rpc(SOL,'getLatestBlockhash',[{'commitment':'confirmed'}])['value']
 h=val['blockhash'];need(isinstance(h,str) and len(b58(h))==32)
 height=uint(val['lastValidBlockHeight'],2**64-1)
 return {'network':'solana','blockhash':h,'lastValidBlockHeight':str(height),'readOnly':True}
class Handler(http.server.BaseHTTPRequestHandler):
 def log_message(self,*a):pass
 def setup(self):super().setup();self.connection.settimeout(8)
 def reply(self,status,obj):
  body=json.dumps(obj,separators=(',',':'),ensure_ascii=True).encode()
  self.send_response(status);self.send_header('Content-Type','application/json; charset=utf-8');self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)
 def do_GET(self):
  if len(self.path)>500:return self.reply(400,{'error':'Invalid request'})
  try:
   p=urllib.parse.urlsplit(self.path)
   if p.path!='/api/wallet-watch' or p.fragment:return self.reply(404,{'error':'Not found'})
   q=urllib.parse.parse_qs(p.query,strict_parsing=True,max_num_fields=3);need(all(len(v)==1 for v in q.values()))
   if q=={'kind':['market']}:kind='market'
   elif q=={'kind':['sol-blockhash']}:kind='sol-blockhash'
   elif set(q)=={'kind','asset','address'} and q['kind'][0] in ('balance','history'):
    kind=q['kind'][0];asset=q['asset'][0];address=validate(asset,q['address'][0])
    if kind=='history' and ASSETS[asset][0]=='ethereum':return self.reply(400,{'error':'Ethereum history unavailable'})
   else:raise ValueError()
  except (ValueError,KeyError):return self.reply(400,{'error':'Invalid asset, public address or request parameters'})
  try:
   result=market() if kind=='market' else sol_blockhash() if kind=='sol-blockhash' else (balance(asset,address) if kind=='balance' else history(asset,address))
  except Exception:return self.reply(503,{'error':'Live data unavailable. No estimated or zero balance substituted.'})
  return self.reply(200,result)
 def do_POST(self):return self.reply(405,{'error':'Read-only service'})
 do_PUT=do_POST;do_DELETE=do_POST;do_PATCH=do_POST;do_OPTIONS=do_POST;do_HEAD=do_POST
class Server(http.server.ThreadingHTTPServer):
 daemon_threads=True
 slots=threading.BoundedSemaphore(10)
 def process_request(self,req,addr):
  if not self.slots.acquire(False):
   req.close();return
  try:super().process_request(req,addr)
  except Exception:self.slots.release();raise
 def process_request_thread(self,*args):
  try:super().process_request_thread(*args)
  finally:self.slots.release()
if __name__=='__main__':Server(('127.0.0.1',PORT),Handler).serve_forever()
