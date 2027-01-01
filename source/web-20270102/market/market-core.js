(function(root){
"use strict";
const stable=new Set("USDT USDC DAI USDS USDE USD1 FDUSD TUSD USDP PYUSD BUSD UST USTC USDD USDB USDO USDT0 EURC EURS EURT RLUSD GUSD USDJ USDX XUSD USDY USDF USDG USDR USDC.E USDT.E CRVUSD SUSD FRAX LUSD BOLD CUSD USBD".split(" "));
const n=v=>v===null||v===""||v===undefined?NaN:Number(v);
function normalize(a){if(!a||!/^\d{1,12}$/.test(String(a.id)))return null;
const x={id:String(a.id),symbol:String(a.symbol||"").slice(0,18),name:String(a.name||"").slice(0,90),rank:n(a.rank),price:n(a.price_usd),h1:n(a.percent_change_1h),d1:n(a.percent_change_24h),cap:n(a.market_cap_usd),volume:n(a.volume_24h_usd)};
if(!x.symbol||!Number.isFinite(x.price)||x.price<=0||!Number.isFinite(x.rank)||x.rank<1)return null;
return x}
function score(a){if(![a.h1,a.d1,a.cap,a.volume].every(Number.isFinite)||a.cap<1e7||a.volume<1e6||stable.has(a.symbol.toUpperCase())||/stablecoin|stable dollar|tether usd|usd coin/i.test(a.name))return null;
const turnover=a.volume/a.cap; return Math.round((Math.min(Math.abs(a.h1),15)*4+Math.min(Math.abs(a.d1),35)*1.3+Math.min(turnover,1)*20)*10)/10}
function rank(data){return data.map(a=>({...a,score:score(a)})).filter(a=>a.score!==null).sort((a,b)=>b.score-a.score||b.volume-a.volume).slice(0,30)}
function candles(data){return data.map(a=>({time:Date.parse(a.time),open:n(a.open),high:n(a.high),low:n(a.low),close:n(a.close),volume:n(a.volume)})).filter(a=>[a.time,a.open,a.high,a.low,a.close].every(Number.isFinite)&&a.low>0&&a.high>=Math.max(a.open,a.close)&&a.low<=Math.min(a.open,a.close)).sort((a,b)=>a.time-b.time)}
const api={normalize,score,rank,candles}; if(typeof module!=="undefined")module.exports=api;else root.TPAMarket=api;
})(globalThis);