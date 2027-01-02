import importlib.util,pathlib
p=pathlib.Path(__file__).with_name('reconcile.py')
spec=importlib.util.spec_from_file_location('rev',p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
rows=[{'id':'abcdef12345678','status':'finished','fromCurrency':'btc','fromNetwork':'btc','toCurrency':'eth','toNetwork':'eth','amountFrom':'0.01','amountTo':'0.2','expectedAmountFrom':'99','profit':'1000'},{'id':'abcdef12345679','status':'waiting','fromCurrency':'btc','fromNetwork':'btc','toCurrency':'eth','toNetwork':'eth','expectedAmountFrom':'100'},{'id':'abcdef12345680','status':'finished','expectedAmountFrom':'20'}]
r=m.reconcile(lambda off:rows)
assert r['finishedProviderReported']==2 and r['finishedMissingActualAmountFields']==1
assert r['actualInputByAssetNetwork']=={'btc:btc':'0.01'}
assert r['commission']['amount'] is None and r['payout']['amount'] is None
try:m.reconcile(lambda off:[rows[0],rows[0]])
except ValueError:pass
else:raise AssertionError('duplicate counted')
print('PASS fixtures: only finished orders, actual amounts, duplicate rejection, no inferred commission')

