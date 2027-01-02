import importlib.util,pathlib
p=pathlib.Path(__file__).with_name('reconcile.py')
spec=importlib.util.spec_from_file_location('rev',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=[
 {'exchangeId':'abcdef12345678','status':'finished','payin':{'currency':'btc','network':'btc','amount':'0.01','expectedAmount':'99'},'payout':{'currency':'usdt','network':'bsc','amount':'100'},'partnerInfo':{'commission':{'currency':'usdt','network':'bsc','amount':'0.4'}}},
 {'exchangeId':'abcdef12345679','status':'waiting','partnerInfo':{'commission':{'currency':'usdt','network':'bsc','amount':'99'}}},
 {'exchangeId':'abcdef12345680','status':'finished','expectedAmountFrom':'20','profit':'1000'}
]
r=m.reconcile(lambda off:rows)
assert r['finishedProviderReported']==2 and r['finishedMissingActualAmountFields']==1
assert r['actualInputByAssetNetwork']=={'btc:btc':'0.01'}
assert r['commission']['byAssetNetwork']=={'usdt:bsc':'0.4'}
assert r['commission']['finishedWithCommissionAmount']==1 and r['commission']['finishedMissingCommissionAmount']==1
assert r['commission']['status']=='partial_provider_reported' and r['payout']['amount'] is None
try:m.reconcile(lambda off:[rows[0],rows[0]])
except ValueError:pass
else:raise AssertionError('duplicate counted')
print('PASS: nested provider schema, finished actual commissions only, missing amounts, duplicate rejection')