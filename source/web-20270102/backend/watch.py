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

# Public market catalogue and arbitrary token balance lookup. No transaction methods.
EVM_NETWORKS = {
 'ethereum':(1,'Ethereum','ETH',ETH),
 'bsc':(56,'BNB Smart Chain','BNB','https://bsc-rpc.publicnode.com'),
 'polygon':(137,'Polygon','POL','https://polygon-bor-rpc.publicnode.com'),
 'arbitrum':(42161,'Arbitrum One','ETH','https://arbitrum-one-rpc.publicnode.com'),
 'optimism':(10,'Optimism','ETH','https://optimism-rpc.publicnode.com'),
 'base':(8453,'Base','ETH','https://base-rpc.publicnode.com'),
 'avalanche':(43114,'Avalanche C-Chain','AVAX','https://avalanche-c-chain-rpc.publicnode.com'),
}
EVM_NETWORKS.update({'lna': (59144, 'Linea', 'ETH', 'https://linea-rpc.publicnode.com'), 'uni': (130, 'Unichain', 'ETH', 'https://unichain-rpc.publicnode.com'), 'mon': (143, 'Monad', 'MON', 'https://rpc.monad.xyz'), 'seievm': (1329, 'Sei', 'SEI', 'https://sei-evm-rpc.publicnode.com'), 'hyperevm': (999, 'HyperEVM', 'HYPE', 'https://rpc.hyperliquid.xyz/evm'), 'okb': (196, 'X Layer', 'OKB', 'https://rpc.xlayer.tech'), 'etc': (61, 'Ethereum Classic', 'ETC', 'https://etc.etcdesktop.com'), 'flr': (14, 'Flare', 'FLR', 'https://flare-api.flare.network/ext/C/rpc'), 'kaia': (8217, 'Kaia', 'KAIA', 'https://public-en.node.kaia.io'), 'xpl': (9745, 'Plasma', 'XPL', 'https://rpc.plasma.to'), 'sonic': (146, 'Sonic', 'S', 'https://sonic-rpc.publicnode.com'), 'chz': (88888, 'Chiliz', 'CHZ', 'https://rpc.chiliz.com'), 'celo': (42220, 'Celo', 'CELO', 'https://forno.celo.org'), 'pulse': (369, 'PulseChain', 'PLS', 'https://pulsechain-rpc.publicnode.com'), 'megaeth': (4326, 'MegaETH', 'ETH', 'https://mainnet.megaeth.com/rpc'), 'hood': (4663, 'Robinhood Chain', 'ETH', 'https://robinhood-rpc.publicnode.com'), 'zksync': (324, 'zkSync Era', 'ETH', 'https://mainnet.era.zksync.io')})
SOL_LOOKUP=SOL
TOKEN_PROGRAMS={'TokenkegQfeZyiNwAJbNbGKPFXCWuBvf9Ss623VQ5DA','TokenzQdBNbLqP5VEhdkAS6EPFLC1PHnBqCXEpPxuEb'}
M_LOCK=threading.Lock()
M_CACHE=None
M_AT=0
PAIR_CACHE=None
PAIR_AT=0
def positive_number(v,zero=False):
 need(isinstance(v,str) and re.fullmatch(r'[0-9]{1,24}(?:\.[0-9]{1,24})?',v))
 n=Decimal(v);need(n>=0 if zero else n>0);return n
def market_all():
 global M_CACHE,M_AT,PAIR_CACHE,PAIR_AT
 with M_LOCK:
  t=time.monotonic()
  if M_CACHE is not None and t-M_AT<35:return M_CACHE
  if PAIR_CACHE is None or t-PAIR_AT>3600:
   p=request('https://api.kraken.com/0/public/AssetPairs');need(p['error']==[]);PAIR_CACHE=p['result'];PAIR_AT=t
  j=request('https://api.kraken.com/0/public/Ticker');need(j['error']==[]);rows=[]
  for k,p in PAIR_CACHE.items():
   try:
    ws=p['wsname'];need(p['status']=='online' and ws.endswith('/USD'))
    s=ws.split('/')[0];s='BTC' if s=='XBT' else s
    need(re.fullmatch('[A-Z0-9.]{1,20}',s) and s not in {'EUR','GBP','CAD','AUD','CHF','JPY','USD'})
    r=j['result'][k];last=positive_number(r['c'][0]);bid=positive_number(r['b'][0]);ask=positive_number(r['a'][0])
    vol=positive_number(r['v'][1],True);vwap=positive_number(r['p'][1],True);op=positive_number(r['o'])
    rows.append({'id':k,'symbol':s,'last':str(last),'bid':str(bid),'ask':str(ask),'volumeUsd':str(vol*vwap),'todayChange':str((last/op-1)*100),'high':str(positive_number(r['h'][1])),'low':str(positive_number(r['l'][1]))})
   except (ValueError,KeyError,TypeError,IndexError,InvalidOperation,ZeroDivisionError):continue
  need(len(rows)>5);rows.sort(key=lambda x:Decimal(x['volumeUsd']),reverse=True)
  M_CACHE={'currency':'USD','items':rows,'count':len(rows),'source':'Kraken public spot markets','observedAt':now(),'readOnly':True};M_AT=t
  return M_CACHE
def lookup_rpc(network,method,params):
 if network=='solana':
  url=SOL_LOOKUP;need(method in ('getGenesisHash','getBalance','getAccountInfo','getTokenAccountsByOwner'))
 else:
  url=EVM_NETWORKS[network][3];need(method in ('eth_chainId','eth_blockNumber','eth_getBalance','eth_getCode','eth_call'))
 j=request(url,{'jsonrpc':'2.0','id':1,'method':method,'params':params})
 need(isinstance(j,dict) and j.get('id')==1 and j.get('jsonrpc')=='2.0' and 'result' in j and 'error' not in j);return j['result']
def networks():
 return {'items':[{'id':'bitcoin','name':'Bitcoin','symbol':'BTC','tokens':False},{'id':'solana','name':'Solana','symbol':'SOL','tokens':True}]+[{'id':k,'name':v[1],'symbol':v[2],'tokens':True,'chainId':v[0]} for k,v in EVM_NETWORKS.items()]}
def lookup_validate(network,address,token):
 if network=='bitcoin':
  need(not token and btc_valid(address));return address.lower() if address.lower().startswith('bc1') else address,''
 if network=='solana':
  need(32<=len(address)<=44 and len(b58(address))==32)
  need(not token or (32<=len(token)<=44 and len(b58(token))==32));return address,token
 need(network in EVM_NETWORKS and re.fullmatch('0x[0-9a-fA-F]{40}',address) and (not token or re.fullmatch('0x[0-9a-fA-F]{40}',token)))
 return address.lower(),token.lower()
def lookup(network,address,token=''):
 address,token=lookup_validate(network,address,token)
 if network=='bitcoin':
  return {**balance('BTC',address),'token':'','symbol':'BTC','networkName':'Bitcoin'}
 extra={}
 if network=='solana':
  need(lookup_rpc(network,'getGenesisHash',[])=='5eykt4UsFv8P8NJdTREpY1vzqKqZKvdpKuc147dw2N9d')
  if not token:
   j=lookup_rpc(network,'getBalance',[address,{'commitment':'finalized'}]);amount=uint(j['value'],2**64-1);dec=9;symbol='SOL'
  else:
   m=lookup_rpc(network,'getAccountInfo',[token,{'encoding':'jsonParsed','commitment':'finalized'}]);mint=m['value'];need(mint and mint['owner'] in TOKEN_PROGRAMS and mint['data']['parsed']['type']=='mint')
   dec=uint(mint['data']['parsed']['info']['decimals'],255)
   j=lookup_rpc(network,'getTokenAccountsByOwner',[address,{'mint':token},{'encoding':'jsonParsed','commitment':'finalized','minContextSlot':uint(m['context']['slot'])}]);need(isinstance(j['value'],list));amount=0;seen=set()
   for a in j['value']:
    key=a['pubkey'];need(key not in seen);seen.add(key)
    obj=a['account'];need(obj['owner']==mint['owner'] and obj['data']['parsed']['type']=='account')
    info=obj['data']['parsed']['info'];need(info['mint']==token and info['owner']==address);ta=info['tokenAmount'];need(ta['decimals']==dec and re.fullmatch('[0-9]{1,20}',ta['amount']));amount+=uint(int(ta['amount']),2**64-1)
   symbol='SPL token'
   if token=='So11111111111111111111111111111111111111112':symbol='WSOL'
  extra={'slot':uint(j['context']['slot'])};source='Solana public mainnet RPC';status='finalized slot';name='Solana'
 else:
  chain,name,symbol,url=EVM_NETWORKS[network]
  need(hexuint(lookup_rpc(network,'eth_chainId',[]))==chain)
  block=lookup_rpc(network,'eth_blockNumber',[]);extra={'block':hexuint(block)};dec=18
  if token:
   code=lookup_rpc(network,'eth_getCode',[token,block]);need(isinstance(code,str) and re.fullmatch('0x(?:[0-9a-fA-F]{2})+',code))
   def call(data):return lookup_rpc(network,'eth_call',[{'to':token,'data':data},block])
   dec=uint(hexuint(call('0x313ce567')),255)
   amount=hexuint(call('0x70a08231'+address[2:].rjust(64,'0')))
   symbol='ERC-20 token'
   try:
    raw=call('0x95d89b41');need(isinstance(raw,str) and len(raw)<=1026 and re.fullmatch('0x[0-9a-fA-F]+',raw));b=bytes.fromhex(raw[2:])
    if len(b)==32:s=b.rstrip(b'\0').decode('ascii')
    else:
     need(len(b)>=64 and int.from_bytes(b[:32],'big')==32);n=int.from_bytes(b[32:64],'big');need(0<n<=24 and len(b)>=64+n);s=b[64:64+n].decode('ascii')
    if re.fullmatch('[A-Za-z0-9._+-]{1,24}',s):symbol=s
   except Exception:pass
  else:amount=hexuint(lookup_rpc(network,'eth_getBalance',[address,block]))
  source=urllib.parse.urlsplit(url).hostname;status='latest observed block (not final)'
 return {'network':network,'networkName':name,'address':address,'token':token,'symbol':symbol,'units':str(amount),'decimals':dec,'source':source,'status':status,'observedAt':now(),'readOnly':True,**extra}


# Fiat reference rates and contract-address-specific indicative valuation.
FX_LOCK=threading.Lock()
FX_CACHE=None
FX_AT=0
V_LOCK=threading.Lock()
V_CACHE={}
V_TIMES=[]
GECKO_NETWORKS={'ethereum':'eth','bsc':'bsc','polygon':'polygon_pos','arbitrum':'arbitrum','optimism':'optimism','base':'base','avalanche':'avax','solana':'solana','lna':'linea','uni':'unichain','mon':'monad','seievm':'sei-evm','hyperevm':'hyperevm','okb':'x-layer','etc':'ethereum_classic','flr':'flare','kaia':'kaia','xpl':'plasma','sonic':'sonic','chz':'chiliz-chain','celo':'celo','pulse':'pulsechain','megaeth':'megaeth','hood':'robinhood','zksync':'zksync'}
def fx_rates():
 import xml.etree.ElementTree as ET
 global FX_CACHE,FX_AT
 with FX_LOCK:
  if FX_CACHE and time.monotonic()-FX_AT<21600:return FX_CACHE
  req=urllib.request.Request('https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml',headers={'User-Agent':'TPA-Wallet-Watch/2.1'})
  with opener.open(req,timeout=5) as r:
   raw=r.read(65537);need(len(raw)<=65536)
  root=ET.fromstring(raw)
  day=next(x for x in root.iter() if 'time' in x.attrib)
  stamp=day.attrib['time'];need(re.fullmatch(r'\d{4}-\d{2}-\d{2}',stamp))
  age=(datetime.now(timezone.utc).date()-datetime.fromisoformat(stamp).date()).days;need(0<=age<=10)
  rates={'EUR':Decimal(1)}
  for x in day:
   c=x.get('currency');n=x.get('rate')
   if c and re.fullmatch('[A-Z]{3}',c):rates[c]=positive_number(n)
  usd=rates['USD'];rates={k:str(n/usd) for k,n in rates.items()}
  FX_CACHE={'rates':rates,'date':stamp,'source':'ECB daily reference rates','readOnly':True};FX_AT=time.monotonic();return FX_CACHE
def valuation_validate(network,token):
 need(network in ('bitcoin','solana') or network in EVM_NETWORKS)
 if token:
  if network=='solana':need(32<=len(token)<=44 and len(b58(token))==32)
  else:need(network in EVM_NETWORKS and re.fullmatch('0x[0-9a-fA-F]{40}',token));token=token.lower()
 return token
def valuation(network,token):
 token=valuation_validate(network,token)
 identity={'network':network,'token':token,'currency':'USD','readOnly':True}
 if not token:
  symbol='BTC' if network=='bitcoin' else 'SOL' if network=='solana' else EVM_NETWORKS[network][2]
  # Only known native-asset identity, never arbitrary ERC-20 ticker matching.
  approved={'BTC','ETH','SOL','BNB','POL','AVAX','ETC','MON','SEI','HYPE','OKB','FLR','KAIA','XPL','CHZ','CELO','PLS'}
  if symbol not in approved:return {**identity,'available':False}
  j=market_all();row=next((x for x in j['items'] if x['symbol']==symbol),None)
  if not row:return {**identity,'available':False}
  return {**identity,'available':True,'usd':row['last'],'source':j['source'],'observedAt':j['observedAt']}
 if network not in GECKO_NETWORKS:return {**identity,'available':False}
 key=(network,token);t=time.monotonic()
 with V_LOCK:
  if key in V_CACHE and t-V_CACHE[key][0]<60:return V_CACHE[key][1]
  V_TIMES[:]=[x for x in V_TIMES if t-x<60]
  if len(V_TIMES)>=12:return {**identity,'available':False}
  V_TIMES.append(t)
 try:
  j=request('https://api.geckoterminal.com/api/v2/simple/networks/'+GECKO_NETWORKS[network]+'/token_price/'+token)
  val=j['data']['attributes']['token_prices'].get(token)
  if val is None:out={**identity,'available':False}
  else:
   need(isinstance(val,str) and re.fullmatch(r'[0-9]{1,30}(?:\.[0-9]{1,60})?',val))
   need(Decimal(val)>0)
   out={**identity,'available':True,'usd':val,'source':'GeckoTerminal DEX indicative price','observedAt':now()}
 except Exception:out={**identity,'available':False}
 with V_LOCK:
  if len(V_CACHE)>=256:V_CACHE.pop(next(iter(V_CACHE)))
  V_CACHE[key]=(t,out)
 return out


# Connected-wallet portfolio: read-only native balances and verified-address token catalogues.
import concurrent.futures
PORTFOLIO_POOL=concurrent.futures.ThreadPoolExecutor(max_workers=12)
PORTFOLIO_SLOTS=threading.BoundedSemaphore(2)
PORTFOLIO_TOKENS={
 'ethereum':{'USDT':('0xdac17f958d2ee523a2206206994597c13d831ec7',6),'USDC':('0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48',6)},
 'bsc':{'USDT':('0x55d398326f99059ff775485246999027b3197955',18),'USDC':('0x8ac76a51cc950d9822d68b83fe1ad97b32cd580d',18)},
 'base':{'USDC':('0x833589fcd6edb6e08f4c7c32d4f71b54bda02913',6)},
 'polygon':{'USDC':('0x3c499c542cef5e3811e1192ce70d8cc03d5c3359',6)},
 'arbitrum':{'USDC':('0xaf88d065e77c8cc2239327c5edb3a432268e5831',6)},
 'optimism':{'USDC':('0x0b2c639c533813f4aa9d7837caf62653d097ff85',6)},
 'avalanche':{'USDC':('0xb97ef9ef8734c71904d8002f8b6bc66dd9c48a6e',6),'USDT':('0x9702230a8ea53601f5cd2dc00fdbc13d4df4a8c7',6)}
}
PORTFOLIO_NATIVE_SYMBOLS={'BTC','ETH','SOL','BNB','POL','AVAX','ETC','MON','SEI','HYPE','OKB','FLR','KAIA','XPL','CHZ','CELO','PLS'}
def p_row(network, name, symbol, token, units, decimals, source):
 return {'network':network,'networkName':name,'symbol':symbol,'token':token,'units':str(units),'decimals':decimals,'balanceSource':source}
CN_NET={'eth':'ethereum','btc':'bitcoin','sol':'solana','matic':'polygon','arb':'arbitrum','op':'optimism','avaxc':'avalanche','avax':'avalanche'}
CN_LOCK=threading.Lock()
CN_CACHE=None
CN_AT=0
def portfolio_catalog():
 global CN_CACHE,CN_AT
 with CN_LOCK:
  if CN_CACHE is not None and time.monotonic()-CN_AT<300:return CN_CACHE
  j=request('http://127.0.0.1:3229/api/changenow/assets');need(j.get('source')=='ChangeNOW' and isinstance(j.get('assets'),list))
  out={}
  for a in j['assets']:
   n=CN_NET.get(a.get('network'),a.get('network'));c=a.get('tokenContract');t=a.get('ticker')
   if not isinstance(t,str) or not re.fullmatch('[a-z0-9._-]{1,32}',t) or not isinstance(c,str):continue
   if n in EVM_NETWORKS and re.fullmatch('0x[0-9a-fA-F]{40}',c):c=c.lower()
   elif n=='solana' and 32<=len(c)<=44 and all(ch in B58 for ch in c) and len(b58(c))==32:pass
   else:continue
   out.setdefault(n,{})[c]=t.upper()
  CN_CACHE=out;CN_AT=time.monotonic();return out
def p_evm_extra(network,address,known,contracts):
 chain,name,symbol,url=EVM_NETWORKS[network];rows=[];failed=0
 items=[(c,t) for c,t in contracts.items() if c not in known]
 for offset in range(0,len(items),40):
  chunk=items[offset:offset+40]
  try:
   req=[{'jsonrpc':'2.0','id':1,'method':'eth_chainId','params':[]}]
   for i,(c,t) in enumerate(chunk):req.append({'jsonrpc':'2.0','id':i+2,'method':'eth_call','params':[{'to':c,'data':'0x70a08231'+address[2:].rjust(64,'0')},'latest']})
   j=request(url,req);need(isinstance(j,list));res={r['id']:r['result'] for r in j if isinstance(r,dict) and r.get('jsonrpc')=='2.0' and 'result' in r and 'error' not in r};need(hexuint(res[1])==chain)
   positive=[]
   for i,(c,t) in enumerate(chunk):
    try:
     amount=hexuint(res[i+2])
     if amount:positive.append((c,t,amount))
    except Exception:failed+=1
   if not positive:continue
   req=[{'jsonrpc':'2.0','id':1,'method':'eth_chainId','params':[]}]+[{'jsonrpc':'2.0','id':i+2,'method':'eth_call','params':[{'to':c,'data':'0x313ce567'},'latest']} for i,(c,t,q) in enumerate(positive)]
   j=request(url,req);need(isinstance(j,list));res={r['id']:r['result'] for r in j if isinstance(r,dict) and r.get('jsonrpc')=='2.0' and 'result' in r and 'error' not in r};need(hexuint(res[1])==chain)
   for i,(c,t,q) in enumerate(positive):
    try:rows.append(p_row(network,name,t,c,q,uint(hexuint(res[i+2]),255),urllib.parse.urlsplit(url).hostname))
    except Exception:failed+=1
  except Exception:failed+=len(chunk)
 return rows,failed
def p_spl(address,contracts):
 rows=[];fail=0;amounts={};seen=set()
 for program in sorted(TOKEN_PROGRAMS):
  try:
   params=[address,{'programId':program},{'encoding':'jsonParsed','commitment':'finalized'}]
   try:j=lookup_rpc('solana','getTokenAccountsByOwner',params)
   except Exception:
    time.sleep(0.6);j=lookup_rpc('solana','getTokenAccountsByOwner',params)
   need(isinstance(j['value'],list))
   for a in j['value']:
    try:
     k=a['pubkey'];need(k not in seen);seen.add(k)
     obj=a['account'];need(obj['owner']==program and obj['data']['parsed']['type']=='account')
     info=obj['data']['parsed']['info'];need(info['owner']==address);mint=info['mint'];need(32<=len(mint)<=44 and len(b58(mint))==32)
     ta=info['tokenAmount'];dec=uint(ta['decimals'],255);need(re.fullmatch('[0-9]{1,20}',ta['amount']))
     q=uint(int(ta['amount']),2**64-1)
     if not q:continue
     old=amounts.get(mint,(0,dec));need(old[1]==dec);amounts[mint]=(old[0]+q,dec)
    except Exception:fail+=1
  except Exception:fail+=1
 for mint,(q,d) in amounts.items():rows.append(p_row('solana','Solana',contracts.get(mint,'SPL token'),mint,q,d,'Solana finalized token accounts'))
 return rows,fail
def p_evm(network,address,contracts=None):
 chain,name,symbol,url=EVM_NETWORKS[network]; known=PORTFOLIO_TOKENS.get(network,{})
 req=[{'jsonrpc':'2.0','id':1,'method':'eth_chainId','params':[]},{'jsonrpc':'2.0','id':2,'method':'eth_getBalance','params':[address,'latest']}]
 for i,(s,(c,d)) in enumerate(known.items()):
  req+= [{'jsonrpc':'2.0','id':3+2*i,'method':'eth_call','params':[{'to':c,'data':'0x313ce567'},'latest']},{'jsonrpc':'2.0','id':4+2*i,'method':'eth_call','params':[{'to':c,'data':'0x70a08231'+address[2:].rjust(64,'0')},'latest']}]
 rows=[];failed=0
 try:
  j=request(url,req);need(isinstance(j,list));res={r['id']:r for r in j if isinstance(r,dict) and r.get('jsonrpc')=='2.0' and 'result' in r and 'error' not in r}
  need(hexuint(res[1]['result'])==chain)
  rows.append(p_row(network,name,symbol,'',hexuint(res[2]['result']),18,urllib.parse.urlsplit(url).hostname))
  for i,(s,(c,d)) in enumerate(known.items()):
   try:
    need(hexuint(res[3+2*i]['result'])==d)
    amount=hexuint(res[4+2*i]['result'])
    if amount:rows.append(p_row(network,name,s,c,amount,d,urllib.parse.urlsplit(url).hostname))
   except Exception:failed+=1
  if contracts:
   extra,bad=p_evm_extra(network,address,{c for c,d in known.values()},contracts);rows.extend(extra);failed+=bad
  return {'network':network,'ok':True,'tokenFailures':failed,'rows':rows}
 except Exception:return {'network':network,'ok':False,'tokenFailures':len(known),'rows':[]}
def p_eth_index(address):
 try:
  j=request('https://api.ethplorer.io/getAddressInfo/'+address+'?apiKey=freekey');need(j['address'].lower()==address)
  tokens=j.get('tokens',[]);need(isinstance(tokens,list));rows={};prices={};invalid=0
  for r in tokens:
   try:
    ti=r['tokenInfo'];a=ti['address'].lower();need(re.fullmatch('0x[0-9a-f]{40}',a))
    raw=str(r['rawBalance']);need(isinstance(raw,str) and re.fullmatch('[0-9]{1,78}',raw));amount=uint(int(raw));dec=int(ti['decimals']);uint(dec,255)
    if not amount:continue
    sym=ti.get('symbol','TOKEN');sym=sym if isinstance(sym,str) and re.fullmatch('[A-Za-z0-9._+ -]{1,24}',sym) else 'TOKEN'
    rows[a]=p_row('ethereum','Ethereum',sym,a,amount,dec,'Ethplorer indexed ERC-20 holdings')
    p=ti.get('price')
    if isinstance(p,dict):
     try:
      rate=Decimal(str(p.get('rate')));ts=int(p.get('ts',0));vol=Decimal(str(p.get('volume24h',0)))
      need(rate.is_finite() and rate>0 and vol.is_finite() and vol>0 and 0<=time.time()-ts<172800)
      prices[a]=(str(rate),'Ethplorer indexed market price')
     except Exception:pass
   except Exception:invalid+=1
  return rows,prices,True,invalid
 except Exception:return {},{},False,0
def p_price_tokens(network,rows):
 if network not in GECKO_NETWORKS:return {}
 addresses=[r['token'] for r in rows if r['token']]
 if not addresses:return {}
 with V_LOCK:
  t=time.monotonic();V_TIMES[:]=[x for x in V_TIMES if t-x<60]
  if len(V_TIMES)>=12:return {}
  V_TIMES.append(t)
 try:
  j=request('https://api.geckoterminal.com/api/v2/simple/networks/'+GECKO_NETWORKS[network]+'/token_price/'+','.join(addresses[:30]))
  out={}
  for a,v in j['data']['attributes']['token_prices'].items():
   try:
    if a in addresses and isinstance(v,str):
     p=Decimal(v);need(p.is_finite() and p>0);out[a]=(str(p),'GeckoTerminal DEX indicative price')
   except Exception:pass
  return out
 except Exception:return {}
def connected_portfolio(network,address):
 address,_=lookup_validate(network,address,'')
 if not PORTFOLIO_SLOTS.acquire(False):raise ValueError('Portfolio temporarily busy')
 try:
  try:
   market=market_all();quotes={r['symbol']:r['last'] for r in market['items'] if r['symbol'] in PORTFOLIO_NATIVE_SYMBOLS}
  except Exception:quotes={}
  rows=[];failed=[];token_failures=0;index_ok=False;indexed_prices={};target=[]
  try:catalog=portfolio_catalog();catalog_ok=True
  except Exception:catalog={};catalog_ok=False
  if network in EVM_NETWORKS:
   target=list(EVM_NETWORKS)
   jobs={n:PORTFOLIO_POOL.submit(p_evm,n,address,catalog.get(n,{})) for n in target}
   index=PORTFOLIO_POOL.submit(p_eth_index,address)
   for n,f in jobs.items():
    t=f.result()
    if not t['ok']:failed.append(n)
    rows.extend(t['rows']);token_failures+=t['tokenFailures']
   erows,indexed_prices,index_ok,invalid=index.result();token_failures+=invalid
   known={(r['network'],r['token']) for r in rows}
   rows.extend(r for a,r in erows.items() if ('ethereum',a) not in known)
  else:
   target=[network]
   try:
    r=lookup(network,address,'');rows.append(p_row(network,r['networkName'],r['symbol'],'',r['units'],r['decimals'],r['source']))
   except Exception:failed.append(network)
   if network=='solana' and network not in failed:
    spl,bad=p_spl(address,catalog.get('solana',{}));rows.extend(spl);token_failures+=bad
  # Per-network token quotes for configured contracts without indexed pricing.
  price_jobs={}
  for n in target:
   remaining=[r for r in rows if r['network']==n and r['token'] and not (n=='ethereum' and r['token'] in indexed_prices)]
   if n=='ethereum':
    # Avoid querying an arbitrary spam-token catalogue; only known contract fallbacks.
    known={v[0] for v in PORTFOLIO_TOKENS['ethereum'].values()}
    remaining=[r for r in remaining if r['token'] in known]
   if remaining:price_jobs[n]=PORTFOLIO_POOL.submit(p_price_tokens,n,remaining)
  price_data={n:f.result() for n,f in price_jobs.items()}
  total=Decimal(0);unpriced=0;valued=0;positive=0
  for r in rows:
   units=Decimal(r['units']);amount=units.scaleb(-r['decimals'])
   r['usdValue']=None;r['priceSource']=None
   if not units:continue
   positive+=1
   q=(indexed_prices.get(r['token']) if r['network']=='ethereum' else None) or price_data.get(r['network'],{}).get(r['token']) if r['token'] else (quotes.get(r['symbol']),'Kraken public USD spot') if r['symbol'] in quotes else None
   if not q:unpriced+=1;continue
   try:
    v=amount*Decimal(q[0]);need(v.is_finite() and v>=0);r['usdValue']=str(v);r['priceSource']=q[1];total+=v;valued+=1
   except Exception:unpriced+=1
  rows.sort(key=lambda r:Decimal(r['usdValue'] or 0),reverse=True)
  nonzero=[r for r in rows if Decimal(r['units'])>0]
  exchange_rows=[r for r in nonzero if not r['token'] or r['token'] in catalog.get(r['network'],{})]
  # Limit display size, never silently exclude rows from the numeric subtotal.
  return {'network':network,'address':address,'readOnly':True,'currency':'USD','totalUsd':str(total) if valued or (not positive and not failed and not token_failures) else None,'valuedAssets':valued,'positiveAssets':positive,'unpricedAssets':unpriced,'networksChecked':len(target)-len(failed),'networksRequested':len(target),'failedNetworks':failed,'tokenFailures':token_failures,'ethereumIndexed':index_ok,'catalogueLimited':network!='bitcoin','exchangeCatalogScanned':catalog_ok,'discoveryScope':'native balances, exchange-listed EVM tokens, indexed Ethereum tokens and Solana token accounts','rows':nonzero[:150],'exchangeRows':exchange_rows,'rowsTruncated':len(nonzero)>150,'observedAt':now()}
 finally:PORTFOLIO_SLOTS.release()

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
   q=urllib.parse.parse_qs(p.query,strict_parsing=True,keep_blank_values=True,max_num_fields=4);need(all(len(v)==1 for v in q.values()))
   if set(q)=={'kind','network','address'} and q['kind']==['portfolio']:
    kind='portfolio';network=q['network'][0];address,_=lookup_validate(network,q['address'][0],'')
   elif q=={'kind':['fx']}:kind='fx'
   elif set(q)=={'kind','network','token'} and q['kind']==['valuation']:
    kind='valuation';network=q['network'][0];token=valuation_validate(network,q['token'][0])
   elif q=={'kind':['market-all']}:kind='market-all'
   elif q=={'kind':['networks']}:kind='networks'
   elif set(q)=={'kind','network','address','token'} and q['kind']==['lookup']:
    kind='lookup';network=q['network'][0];address,token=lookup_validate(network,q['address'][0],q['token'][0])
   elif q=={'kind':['market']}:kind='market'
   elif q=={'kind':['sol-blockhash']}:kind='sol-blockhash'
   elif set(q)=={'kind','asset','address'} and q['kind'][0] in ('balance','history'):
    kind=q['kind'][0];asset=q['asset'][0];address=validate(asset,q['address'][0])
    if kind=='history' and ASSETS[asset][0]=='ethereum':return self.reply(400,{'error':'Ethereum history unavailable'})
   else:raise ValueError()
  except (ValueError,KeyError):return self.reply(400,{'error':'Invalid asset, public address or request parameters'})
  try:
   result=connected_portfolio(network,address) if kind=='portfolio' else fx_rates() if kind=='fx' else valuation(network,token) if kind=='valuation' else market_all() if kind=='market-all' else networks() if kind=='networks' else lookup(network,address,token) if kind=='lookup' else market() if kind=='market' else sol_blockhash() if kind=='sol-blockhash' else (balance(asset,address) if kind=='balance' else history(asset,address))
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
