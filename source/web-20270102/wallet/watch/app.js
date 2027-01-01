'use strict';
const el=id=>document.getElementById(id);
const api='/api/wallet-watch';
const links={bitcoin:'https://blockstream.info/address/',ethereum:'https://etherscan.io/address/',solana:'https://explorer.solana.com/address/'};
const txLinks={bitcoin:'https://blockstream.info/tx/',solana:'https://explorer.solana.com/tx/'};
let revision=0,selection=null;
async function query(params){
 const r=await fetch(api+'?'+new URLSearchParams(params),{cache:'no-store',credentials:'omit',signal:AbortSignal.timeout(15000),referrerPolicy:'no-referrer'});
 const j=await r.json();if(!r.ok)throw Error(j.error||'Live data unavailable');if(j.readOnly!==true)throw Error('Unverified response');return j;
}
function units(v,d){
 if(typeof v!=='string'||!/^\d+$/.test(v)||!Number.isInteger(d)||d<0||d>18)throw Error('Invalid balance response');
 const a=v.padStart(d+1,'0');return d?a.slice(0,-d)+(a.slice(-d).replace(/0+$/,'')?'.'+a.slice(-d).replace(/0+$/,''):''):a;
}
function addText(parent,name,text){const n=document.createElement(name);n.textContent=text;parent.append(n);return n}
async function refreshMarket(){
 const b=el('market-refresh');b.disabled=true;el('market').replaceChildren();el('market-status').textContent='Loading current quotes…';
 try{const j=await query({kind:'market'});if(j.executable!==false||j.currency!=='USD')throw Error('Invalid quote');
  const frag=document.createDocumentFragment();
  for(const a of ['BTC','ETH','SOL','USDC','USDT']){const p=j.prices[a];if(!p||![p.bid,p.ask].every(v=>typeof v==='string'&&/^\d+(\.\d+)?$/.test(v)))throw Error('Invalid quote');const n=document.createElement('article');addText(n,'span',a);addText(n,'strong','$'+p.bid);addText(n,'span','Ask $'+p.ask);frag.append(n);}
  el('market').append(frag);el('market-status').textContent=j.source+' · '+new Date(j.observedAt).toLocaleString();
 }catch(e){el('market').replaceChildren();el('market-status').textContent='Market unavailable. No fictional price displayed.'}
 finally{b.disabled=false}
}
function clear(){revision++;selection=null;el('balance').hidden=true;el('history-panel').hidden=true;el('transactions').replaceChildren();el('history-status').textContent='';el('balance-status').textContent='';el('history').disabled=false;}
el('asset').addEventListener('change',clear);el('address').addEventListener('input',clear);
el('watch').addEventListener('submit',async e=>{e.preventDefault();clear();const id=revision,asset=el('asset').value,address=el('address').value.trim();el('balance-status').textContent='Reading public mainnet data…';
 try{const j=await query({kind:'balance',asset,address});if(id!==revision)return;
  const network={BTC:'bitcoin',ETH:'ethereum',USDC:'ethereum',USDT:'ethereum',SOL:'solana'}[asset];
  if(j.asset!==asset||j.network!==network||(network==='ethereum'||address.toLowerCase().startsWith('bc1')?j.address.toLowerCase()!==address.toLowerCase():j.address!==address))throw Error('Unexpected asset or address');
  el('amount').textContent=units(j.units,j.decimals)+' '+j.asset;el('source').textContent=j.source+' · '+j.status;el('observed').textContent='Observed '+new Date(j.observedAt).toLocaleString();el('contract').textContent=j.contract?'Token contract: '+j.contract:'';el('explorer').href=links[j.network]+encodeURIComponent(j.address);el('balance').hidden=false;el('balance-status').textContent='';selection={asset,address,network};el('history-panel').hidden=!['bitcoin','solana'].includes(network);
 }catch(e){if(id===revision)el('balance-status').textContent=e.message||'Live data unavailable.'}
});
el('history').addEventListener('click',async()=>{if(!selection)return;const id=revision,s=selection;el('history').disabled=true;el('history-status').textContent='Loading…';el('transactions').replaceChildren();
 try{const j=await query({kind:'history',asset:s.asset,address:s.address});if(id!==revision)return;if(j.network!==s.network||!Array.isArray(j.items))throw Error('Invalid history');
  for(const i of j.items){const li=document.createElement('li'),a=document.createElement('a');a.href=txLinks[j.network]+encodeURIComponent(i.id);a.textContent=i.id;a.target='_blank';a.rel='noopener noreferrer';li.append(a,document.createTextNode(' · '+i.status+' · '+i.height));el('transactions').append(li);}
  el('history-status').textContent=j.items.length?'Latest '+j.items.length+' transactions/signatures · '+j.source:'No confirmed transactions returned.';
 }catch(e){if(id===revision)el('history-status').textContent='History unavailable.'}finally{if(id===revision)el('history').disabled=false}
});
el('market-refresh').addEventListener('click',refreshMarket);refreshMarket();
