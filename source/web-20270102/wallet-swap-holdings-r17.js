(()=>{'use strict';
const g=id=>document.getElementById(id),from=g('r2-from'),to=g('r2-to'),bar=g('r17-swap-account'),bal=g('r17-swap-balance');if(!from||!bar||!bal)return;
const canon=n=>({eth:'ethereum',btc:'bitcoin',sol:'solana',matic:'polygon',arb:'arbitrum',op:'optimism',avax:'avalanche',avaxc:'avalanche'}[n]||n);
const name=n=>({ethereum:'Ethereum',bitcoin:'Bitcoin',solana:'Solana',bsc:'BNB Smart Chain',polygon:'Polygon',arbitrum:'Arbitrum',optimism:'Optimism',avalanche:'Avalanche C-Chain',trx:'TRON',xrp:'XRP Ledger',ada:'Cardano',doge:'Dogecoin'}[canon(n)]||n);
const context=()=>window.TPAWalletUI?.current(),cat=()=>window.TPASwapCatalog?.items()||[];
const identity=c=>c?canon(c.network)+':'+c.address.toLowerCase():'';
const key=a=>a.ticker+':'+a.network;
const contract=(n,x)=>typeof x==='string'&&x?(canon(n)==='solana'?x:x.toLowerCase()):'';
function value(r){const u=String(r.units),d=Number(r.decimals);if(!/^\d{1,78}$/.test(u)||!Number.isInteger(d)||d<0||d>255||BigInt(u)<=0n)return null;const p=u.padStart(d+1,'0');return d?p.slice(0,-d)+(p.slice(-d).replace(/0+$/,'')?'.'+p.slice(-d).replace(/0+$/,''):''):p}
let rows=new Map(),last='',manual=false,automatic=false,quick=null;
function update(){
 const c=context(),id=identity(c);if(id!==last){last=id;manual=false;quick=null}
 const inventory=window.TPAHoldings?.snapshot(),assets=cat(),fresh=inventory&&c&&String(inventory.address).toLowerCase()===String(c.address).toLowerCase()&&canon(inventory.network)===canon(c.network);
 rows=new Map();
 if(fresh)for(const r of [...(inventory.rows||[]),...(inventory.exchangeRows||[])]){
  const amount=value(r);if(!amount)continue;
  const a=assets.find(a=>a.sell&&canon(a.network)===canon(r.network)&&(r.token?contract(a.network,a.tokenContract)===contract(r.network,r.token):!a.tokenContract&&a.ticker.toLowerCase()===String(r.symbol).toLowerCase()));
  if(a)rows.set(key(a),{amount,network:a.network,ticker:a.ticker,usd:r.usdValue});
 }
 if(c&&quick&&quick.id===id&&/^\d+(?:\.\d+)?$/.test(quick.amount)&&Number(quick.amount)>0){
  const a=assets.find(a=>a.sell&&!a.tokenContract&&canon(a.network)===canon(c.network)&&a.ticker===c.ticker.toLowerCase());
  if(a&&!rows.has(key(a)))rows.set(key(a),{amount:quick.amount,network:a.network,ticker:a.ticker});
 }
 if(c&&!manual&&!from.disabled&&rows.size){
  const preferred=[...rows].find(([,r])=>canon(r.network)===canon(c.network))||[...rows][0];
  if(preferred&&from.value!==preferred[0]&&[...from.options].some(o=>o.value===preferred[0])){
   automatic=true;from.value=preferred[0];from.dispatchEvent(new Event('input',{bubbles:true}));automatic=false;
  }
 }
 bar.replaceChildren();const label=document.createElement('span');
 if(c){label.textContent='Connected · '+c.address.slice(0,6)+'…'+c.address.slice(-4)+' · '+name(c.network);bar.append(label);const b=document.createElement('button');b.type='button';b.textContent='Refresh balances';b.onclick=()=>window.TPAHoldings?.refresh();bar.append(b)}
 else{label.textContent='Connect your wallet to see available assets';bar.append(label);const b=document.createElement('button');b.type='button';b.textContent='Connect wallet';b.setAttribute('data-w3-connect','');bar.append(b)}
 const r=rows.get(from.value),phase=window.TPAHoldings?.phase();
 bal.textContent=!c?'':r?'Available: '+r.amount+' '+r.ticker.toUpperCase()+' · '+name(r.network):phase==='loading'?'Detecting available wallet assets…':phase==='unavailable'?'Balance unavailable — refresh to retry':'No detected balance for this asset / network';
 if(r&&canon(r.network)!==canon(c.network))bal.textContent+=' · switch wallet to this network before signing';
 window.dispatchEvent(new Event('tpa-swap-holdings-updated'));
}
window.TPASwapHoldings=Object.freeze({get:k=>rows.get(k)||null,entries:()=>Array.from(rows.entries()),connected:()=>!!context(),phase:()=>window.TPAHoldings?.phase()});
from.addEventListener('input',()=>{if(!automatic)manual=true;if(!automatic)update()});
g('r2-flip')?.addEventListener('click',()=>queueMicrotask(()=>{manual=true;update()}));
for(const event of ['tpa-holdings-change','tpa-swap-catalog','tpa-wallet-change'])window.addEventListener(event,update);
window.addEventListener('tpa-wallet-invalidated',()=>{rows.clear();quick=null;bal.textContent='Checking wallet connection…';window.dispatchEvent(new Event('tpa-swap-holdings-updated'))});
window.addEventListener('tpa-wallet-balance',e=>{const c=context();if(c&&e.detail&&canon(c.network)===canon(e.detail.network)){quick={id:identity(c),amount:String(e.detail.amount)};update()}});
update();
})();
