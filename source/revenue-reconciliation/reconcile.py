#!/usr/bin/env python3
"""Owner-only ChangeNOW exchange reconciliation. No transfer, payout or public API."""
import collections, datetime, decimal, getpass, json, os, pathlib, re, stat, sys, tempfile, urllib.error, urllib.parse, urllib.request
BASE='https://api.changenow.io/v2/exchanges'
KEY=pathlib.Path('/etc/tpa-changenow/private.env')
OUT=pathlib.Path('/var/lib/tpa-partner-revenue/latest.json')
MAX=4_000_000
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def safe_key(value):
    if not re.fullmatch(r'[A-Za-z0-9_+=./:-]{20,300}',value): raise ValueError('Invalid key format')
    return value
def set_key():
    value=safe_key(getpass.getpass('ChangeNOW private API key (hidden): ').strip())
    if KEY.exists(): raise ValueError('Key already exists; owner must rotate separately')
    fd=os.open(KEY,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    with os.fdopen(fd,'w') as f: f.write(value+'\n')
    print('Private key saved; not displayed.')
def get_key():
    # systemd credential for unprivileged worker; root CLI uses restricted file
    d=os.environ.get('CREDENTIALS_DIRECTORY')
    p=pathlib.Path(d)/'private.env' if d else KEY
    if not p.is_file(): raise FileNotFoundError('Private API credential missing')
    if not d and (p.stat().st_uid!=0 or stat.S_IMODE(p.stat().st_mode)!=0o600): raise PermissionError('Invalid credential permissions')
    return safe_key(p.read_text().strip())
def pull(key,offset):
    u=BASE+'?'+urllib.parse.urlencode({'limit':50,'offset':offset})
    req=urllib.request.Request(u,headers={'x-changenow-api-key':key,'Accept':'application/json','User-Agent':'TPA-Owner-Reconciliation/1.0'})
    with urllib.request.build_opener(NoRedirect()).open(req,timeout=20) as r:
        if r.status!=200: raise ValueError('Provider response')
        data=r.read(MAX+1)
        if len(data)>MAX: raise ValueError('Response too large')
        j=json.loads(data,parse_float=decimal.Decimal)
    if isinstance(j,list): return j
    if isinstance(j,dict):
        matches=[j[k] for k in ('exchanges','transactions','data','items') if isinstance(j.get(k),list)]
        if len(matches)==1:return matches[0]
    raise ValueError('Unknown provider response schema')
def asset(x):
    if not isinstance(x,str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,32}',x):return None
    return x.lower()
def positive(x):
    try:
        n=decimal.Decimal(str(x))
        return n if n.is_finite() and 0<n<decimal.Decimal('1e40') else None
    except (decimal.InvalidOperation,ValueError):return None
def reconcile(fetch):
    counts=collections.Counter(); seen={}; received=collections.defaultdict(decimal.Decimal); sent=collections.defaultdict(decimal.Decimal)
    missing=0; commission_missing=0; commission_rows=0; commissions=collections.defaultdict(decimal.Decimal)
    for offset in range(0,10000,50):
        rows=fetch(offset)
        if not isinstance(rows,list) or len(rows)>50:raise ValueError('Invalid pagination')
        for r in rows:
            if not isinstance(r,dict):raise ValueError('Invalid row')
            oid=r.get('exchangeId') or r.get('id')
            if not isinstance(oid,str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}',oid):raise ValueError('Invalid order identity')
            status=r.get('status')
            if not isinstance(status,str) or not re.fullmatch(r'[a-zA-Z_-]{1,40}',status):raise ValueError('Invalid status')
            status=status.lower()
            if oid in seen:
                # Pagination changes while reading: no duplicate counting, no pretending to have a complete snapshot.
                raise ValueError('Duplicate order in provider pagination; retry')
            seen[oid]=status;counts[status]+=1
            if status!='finished':continue
            # Only actual fields, never expected/quoted values. Missing values remain unverified.
            payin=r.get('payin') if isinstance(r.get('payin'),dict) else {}
            payout=r.get('payout') if isinstance(r.get('payout'),dict) else {}
            a,b=asset(payin.get('currency') or r.get('fromCurrency')),asset(payout.get('currency') or r.get('toCurrency'))
            an,bn=asset(payin.get('network') or r.get('fromNetwork')),asset(payout.get('network') or r.get('toNetwork'))
            av,bv=positive(payin.get('amount',r.get('amountFrom'))),positive(payout.get('amount',r.get('amountTo')))
            if not all((a,b,an,bn,av,bv)):missing+=1
            else:
                sent[a+':'+an]+=av;received[b+':'+bn]+=bv
            info=r.get('partnerInfo')
            c=info.get('commission') if isinstance(info,dict) else None
            if isinstance(c,dict):
                ca,cn=asset(c.get('currency')),asset(c.get('network'))
                cv=positive(c.get('amount'))
                if ca and cn and cv is not None:
                    commissions[ca+':'+cn]+=cv;commission_rows+=1
                elif ca and cn and isinstance(c.get('amount'),(int,decimal.Decimal,str)) and not isinstance(c.get('amount'),bool) and str(c['amount']) in ('0','0.0','0.00'):
                    commissions[ca+':'+cn]+=decimal.Decimal(0);commission_rows+=1
                else:commission_missing+=1
            else:commission_missing+=1
        if len(rows)<50:break
    else:raise ValueError('Pagination safety limit reached; incomplete report')
    return {'status':'provider_snapshot','asOfUtc':now(),'source':'ChangeNOW authenticated partner exchange list','scope':'All returned API-account orders; not an audited financial statement','orders':len(seen),'statusCounts':dict(sorted(counts.items())),'finishedProviderReported':counts['finished'],'finishedMissingActualAmountFields':missing,'actualInputByAssetNetwork':{k:str(v) for k,v in sorted(sent.items())},'actualOutputByAssetNetwork':{k:str(v) for k,v in sorted(received.items())},'commission':{'status':'provider_reported' if not commission_missing else 'partial_provider_reported','source':'ChangeNOW partnerInfo.commission.amount on finished exchanges','byAssetNetwork':{k:str(v) for k,v in sorted(commissions.items())},'finishedWithCommissionAmount':commission_rows,'finishedMissingCommissionAmount':commission_missing,'reason':'Per-exchange amounts; not a confirmed withdrawable balance.'},'payout':{'status':'not_verified','amount':None}}
def atomic_write(report):
    OUT.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
    fd,p=tempfile.mkstemp(dir=OUT.parent,prefix='.snapshot-')
    try:
        with os.fdopen(fd,'w') as f:
            json.dump(report,f,indent=2);f.write('\n');f.flush();os.fsync(f.fileno())
        os.replace(p,OUT)
    finally:
        if os.path.exists(p):os.unlink(p)
def main():
    if sys.argv[1:]==['--set-key']:
        if os.geteuid()!=0:raise PermissionError('Root operator only')
        set_key();return
    if sys.argv[1:]==['--show']:
        print(OUT.read_text());return
    if len(sys.argv)>1:raise ValueError('Unknown argument')
    try:
        k=get_key();report=reconcile(lambda off:pull(k,off))
        atomic_write(report);print('Provider report refreshed; no commission inferred.')
    except FileNotFoundError: 
        atomic_write({'status':'blocked_missing_private_key','asOfUtc':now(),'commission':{'status':'not_verified','amount':None}});print('Missing private credential; no accounting claim.');sys.exit(3)
    except urllib.error.HTTPError as e:
        print('Provider HTTP',e.code,'; previous snapshot not replaced');sys.exit(4)
    except Exception as e:
        print('Report failed:',type(e).__name__,'; previous snapshot not replaced');sys.exit(5)
if __name__=='__main__':
    main()

