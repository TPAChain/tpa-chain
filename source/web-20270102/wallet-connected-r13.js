(()=>{'use strict';
const g=id=>document.getElementById(id), bar=g('connected-wallet-summary'), holdings=g('connected-holdings');if(!bar||!window.TPAWalletUI||!window.TPAValues)return;
const cur=TPAValues.select('connected-currency');g('connected-currency-slot').append(cur);
const aliases={eth:'ethereum',btc:'bitcoin',sol:'solana',arb:'arbitrum',op:'optimism',avax:'avalanche',avaxc:'avalanche',matic:'polygon'};
let key='',data=null,controller=null,generation=0,renderVersion=0,last=0,phase='idle';
const publish=()=>window.dispatchEvent(new Event('tpa-holdings-change'));
window.TPAHoldings=Object.freeze({snapshot:()=>data,phase:()=>phase,refresh:()=>update(true)});
function clear(text){data=null;phase=text.startsWith('Reading')||text.startsWith('Checking')?'loading':text?'unavailable':'idle';publish();++renderVersion;g('connected-total').textContent='—';g('connected-scope').textContent=text;g('connected-rows').replaceChildren();g('connected-holdings-note').textContent=text}
function amount(r){const u=String(r.units),d=Number(r.decimals);if(!/^\d+$/.test(u)||!Number.isInteger(d)||d<0||d>255)return '—';const padded=u.padStart(d+1,'0'),whole=d?padded.slice(0,-d):padded,frac=d?padded.slice(-d).replace(/0+$/,''):'';return whole+(frac?'.'+frac:'')}
async function render(){if(!data)return;const d=data,v=++renderVersion;const rows=d.rows||[];const total=d.totalUsd===null||d.totalUsd===undefined?null:Number(d.totalUsd);
const scope=d.networksChecked!==undefined?d.networksChecked+' networks checked':String(d.network||'');
const partial=d.catalogueLimited||d.failedNetworks?.length>0||d.tokenFailures>0||d.unpricedAssets>0;
let note=(partial?'Partial coverage · ':'')+scope+' · '+(d.valuedAssets??0)+' priced / '+(d.positiveAssets??0)+' assets';if(d.catalogueLimited)note+=' · token coverage limited';if(d.network==='solana')note+=' · SOL and token accounts';if(d.ethereumIndexed===false&&d.catalogueLimited&&d.network!=='solana')note+=' · Ethereum token index unavailable';if(d.failedNetworks?.length)note+=' · '+d.failedNetworks.length+' networks unavailable';if(d.rowsTruncated)note+=' · list truncated';
g('connected-scope').textContent=note;g('connected-holdings-note').textContent=note;
const format=async n=>{if(n===null||n===undefined||!Number.isFinite(Number(n)))return '—';try{return (await TPAValues.format(Number(n),cur.value)).text}catch{return 'Unavailable'}};
const [formatted,values]=await Promise.all([format(total),Promise.all(rows.map(r=>format(r.usdValue??r.valueUsd??r.usd)))]);
if(v!==renderVersion)return;g('connected-total').textContent=total===null?'Value unavailable':'≈ '+formatted;
const frag=document.createDocumentFragment();for(let i=0;i<rows.length;i++){const r=rows[i],tr=document.createElement('tr');for(const value of [r.symbol??r.ticker??r.asset??'Token',r.networkName||r.network,amount(r),values[i]]){const td=document.createElement('td');td.textContent=String(value??'—');tr.append(td)}frag.append(tr)}g('connected-rows').replaceChildren(frag);
}
async function update(force=false){const c=TPAWalletUI.current();if(!c){controller?.abort();++generation;key='';bar.hidden=true;holdings.hidden=true;clear('');return}bar.hidden=false;holdings.hidden=false;const network=aliases[c.network]||c.network;const k=network+':'+c.address;g('connected-account').textContent='Connected · '+c.address.slice(0,6)+'…'+c.address.slice(-4);
if(!force&&k===key&&(controller||Date.now()-last<60000))return;controller?.abort();const mine=++generation;key=k;last=0;clear('Reading live balances…');const ctrl=new AbortController();controller=ctrl;const timer=setTimeout(()=>ctrl.abort(),60000);g('connected-refresh').disabled=true;
try{const res=await fetch('/api/wallet-watch?'+new URLSearchParams({kind:'portfolio',network,address:c.address}),{cache:'no-store',credentials:'omit',signal:ctrl.signal});if(!res.ok)throw Error();const d=await res.json();if(mine!==generation)return;if(String(d.address).toLowerCase()!==c.address.toLowerCase()||d.network!==network||!Array.isArray(d.rows))throw Error();data=d;phase='ready';last=Date.now();publish();await render()}catch{if(mine===generation)clear('Live wallet value unavailable · refresh to retry')}finally{clearTimeout(timer);if(mine===generation){controller=null;g('connected-refresh').disabled=false}}
}
window.addEventListener('tpa-wallet-change',()=>update());window.addEventListener('tpa-wallet-invalidated',()=>{controller?.abort();controller=null;++generation;key='';clear('Checking wallet connection…')});window.addEventListener('tpa-currency-change',render);g('connected-refresh').addEventListener('click',()=>update(true));update();
})();