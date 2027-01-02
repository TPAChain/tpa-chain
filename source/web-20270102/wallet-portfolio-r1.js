(()=>{'use strict';
const get=id=>document.getElementById(id), form=get('mainnet-portfolio-form');
if(!form)return;
const fields={bitcoin:get('mp-btc'),ethereum:get('mp-eth'),solana:get('mp-sol')};
const assets=[['BTC','bitcoin'],['ETH','ethereum'],['USDC','ethereum'],['USDT','ethereum'],['SOL','solana']];
const result=get('mp-results'),status=get('mp-status'),total=get('mp-total'),submit=get('mp-refresh'),save=get('mp-save');
let revision=0;const storageKey='tpa-mainnet-public-addresses-v1';
const currency=TPAValues.select('portfolio-currency');get('portfolio-currency-slot').append(currency);let valuedRows=[],lastTotal=null,renderRevision=0;async function renderCurrency(){const id=++renderRevision,cur=currency.value;for(const x of valuedRows){try{const y=await TPAValues.format(x.usd,cur);if(id!==renderRevision)return;x.cell.textContent=y.text;}catch{if(id===renderRevision)x.cell.textContent='Unavailable'}}if(lastTotal!==null){try{const y=await TPAValues.format(lastTotal.usd,cur);if(id===renderRevision)total.textContent=y.text+(lastTotal.partial?' (partial)':'')}catch{if(id===renderRevision)total.textContent='Value unavailable'}}}currency.addEventListener('change',renderCurrency);currency.addEventListener('input',renderCurrency);
const read=()=>Object.fromEntries(Object.entries(fields).map(([k,v])=>[k,v.value.trim()]));
const valid=(n,a)=>n==='ethereum'?/^0x[0-9a-fA-F]{40}$/.test(a):n==='bitcoin'?/^(?:bc1[ac-hj-np-z02-9]{11,87}|[13][1-9A-HJ-NP-Za-km-z]{25,34})$/i.test(a):/^[1-9A-HJ-NP-Za-km-z]{32,44}$/.test(a);
const clear=()=>{revision++;renderRevision++;valuedRows=[];lastTotal=null;result.replaceChildren();total.textContent='—';status.textContent='Enter public addresses and select Refresh balances.';submit.disabled=false;};
function cell(row,v){const c=document.createElement('td');c.textContent=v;row.append(c);}
function row(asset,network,amount,val,info){const r=document.createElement('tr');for(const v of [asset,network,amount,'—',info])cell(r,v);if(typeof val==='number')valuedRows.push({usd:val,cell:r.children[3]});result.append(r);}
function units(raw,d){if(typeof raw!=='string'||!/^\d{1,78}$/.test(raw)||!Number.isInteger(d)||d<0||d>18)throw Error('Invalid response');const s=raw.padStart(d+1,'0');return d?s.slice(0,-d)+(s.slice(-d).replace(/0+$/,'')?'.'+s.slice(-d).replace(/0+$/,''):''):s;}
const pause=ms=>new Promise(r=>setTimeout(r,ms));
async function api(q){for(let i=0;i<2;i++){await pause(i?1400:650);try{const r=await fetch('/api/wallet-watch?'+new URLSearchParams(q),{cache:'no-store',credentials:'omit',referrerPolicy:'no-referrer',signal:AbortSignal.timeout(15000)});if([429,502,503,504].includes(r.status)&&!i)continue;if(!r.ok)throw Error('Data unavailable');const j=await r.json();if(j.readOnly!==true)throw Error('Invalid response');return j;}catch(e){if(i)throw e;}}throw Error('Data unavailable');}
try{const stored=JSON.parse(localStorage.getItem(storageKey)||'null');if(stored&&typeof stored==='object'){for(const [n,f] of Object.entries(fields))if(typeof stored[n]==='string'&&valid(n,stored[n]))f.value=stored[n];save.checked=true;}}catch{}
for(const f of Object.values(fields))f.addEventListener('input',clear);
save.addEventListener('change',()=>{if(!save.checked)try{localStorage.removeItem(storageKey);}catch{}});
get('mp-clear').addEventListener('click',()=>{for(const f of Object.values(fields))f.value='';save.checked=false;try{localStorage.removeItem(storageKey);}catch{}clear();});
form.addEventListener('submit',async e=>{
 e.preventDefault();clear();const id=revision,addresses=read(),selected=assets.filter(([,n])=>addresses[n]);
 if(!selected.length){status.textContent='Enter at least one public address.';return;}
 for(const [n,a] of Object.entries(addresses))if(a&&!valid(n,a)){status.textContent='Invalid '+n+' mainnet address.';return;}
 if(save.checked)try{localStorage.setItem(storageKey,JSON.stringify(addresses));}catch{status.textContent='Local storage unavailable.';}
 submit.disabled=true;status.textContent='Loading verified on-chain balances and indicative USD quotes…';
 let quotes=null,sum=0,valued=0,loaded=0;try{const q=await api({kind:'market'});if(q.currency==='USD'&&q.executable===false)quotes=q.prices;}catch{}
 for(const [asset,network] of selected){if(id!==revision)return;
  try{const a=addresses[network],j=await api({kind:'balance',asset,address:a});if(id!==revision)return;
   const matches=network==='ethereum'||(network==='bitcoin'&&a.toLowerCase().startsWith('bc1'))?j.address?.toLowerCase()===a.toLowerCase():j.address===a;
   if(j.asset!==asset||j.network!==network||!matches)throw Error('Unexpected response');
   const amount=units(j.units,j.decimals);loaded++;const price=quotes?.[asset]?.bid;let val='—';
   if(typeof price==='string'&&/^\d+(\.\d+)?$/.test(price)&&Number.isFinite(Number(amount)*Number(price))){const v=Number(amount)*Number(price);sum+=v;valued++;val=v;}
   row(asset,network,amount+' '+asset,val,j.status+' · '+j.source);
  }catch{if(id!==revision)return;row(asset,network,'Unavailable','—','No balance substituted');}
 }
 if(id!==revision)return;
 if(valued)lastTotal={usd:sum,partial:valued<selected.length};await renderCurrency();
 status.textContent=loaded+' of '+selected.length+' balances retrieved. '+valued+' valued using indicative Kraken spot bids. '+(valued<selected.length?'Missing balances or prices are excluded. ':'')+'Only the selected public addresses and supported assets are included.';
 submit.disabled=false;
});
})();