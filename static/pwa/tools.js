/* Calculatrice scientifique + caractères spéciaux, 100 % hors ligne. */
(()=>{
const chem=/chemistry/.test(location.pathname);
const SYM=chem?['₀','₁','₂','₃','₄','₅','₆','₇','₈','₉','⁰','¹','²','³','⁴','⁵','⁶','⁷','⁸','⁹','⁺','⁻','→','⇌','↑','↓','Δ','λ','ν','×','°','mol','nm','J','Hz']
 :['Δ','ΔP','Δt','θ','π','×','÷','√','²','³','≈','±','→','←','°','m/s','m/s²','kg','N','N·s','kg·m/s','J','−'];
const KEYS=['DEG','(',')','C','⌫','sin','cos','tan','log','ln','√','x²','xʸ','π','e','7','8','9','÷','1/x','4','5','6','×','±','1','2','3','−','Ans','0','.','EXP','+','='];
let field=null,expr='',deg=true,ans=0;
const css=document.createElement('style');
css.textContent=`#tl{position:fixed;left:8px;bottom:8px;z-index:9999;direction:ltr;font:16px system-ui}
#tl>div{background:#fff;color:#17383c;border:1px solid #9bb;border-radius:12px;padding:8px;width:min(300px,92vw);max-height:60vh;overflow:auto;margin-bottom:6px}
#tl button{font:inherit;padding:8px 4px;min-width:40px;border:1px solid #cdd;border-radius:8px;background:#f4f7f7;color:#17383c;cursor:pointer}
#tl .g{display:grid;grid-template-columns:repeat(5,1fr);gap:4px}#tl output{display:block;text-align:right;min-height:2.6em;word-break:break-all}
#tl .t{background:#245e65;color:#fff;margin-right:6px;padding:10px 14px}body{padding-bottom:70px}`;
document.head.append(css);
const root=document.createElement('div');root.id='tl';
root.innerHTML=`<div hidden><output></output><div class="g">${KEYS.map(k=>`<button type="button" data-k="${k}">${k}</button>`).join('')}</div></div>
<div hidden><div class="g">${SYM.map(s=>`<button type="button" data-s="${s}">${s}</button>`).join('')}</div></div>
<button type="button" class="t" data-p="0">🧮</button><button type="button" class="t" data-p="1">Ω ²</button>`;
document.body.append(root);
const [calc,sym]=root.children,out=calc.querySelector('output');
document.addEventListener('focusin',e=>{if(e.target.matches('input:not([type=radio]):not([type=checkbox]),textarea'))field=e.target});
function value(){
  const f={S:x=>Math.sin(deg?x*Math.PI/180:x),C:x=>Math.cos(deg?x*Math.PI/180:x),T:x=>Math.tan(deg?x*Math.PI/180:x),L:Math.log10,N:Math.log,R:Math.sqrt};
  const js=expr.replace(/sin|cos|tan|log|ln|√|Ans|π|e(?![+\-\d])|×|÷|−|\^/g,t=>({sin:'S',cos:'C',tan:'T',log:'L',ln:'N','√':'R',Ans:`(${ans})`,'π':`(${Math.PI})`,e:`(${Math.E})`,'×':'*','÷':'/','−':'-','^':'**'})[t]);
  try{const v=Function(...Object.keys(f),`"use strict";return (${js})`)(...Object.values(f));return Number.isFinite(v)?Number(v.toPrecision(12)):null}catch(e){return null}
}
function key(k){
  if(k==='C')expr='';
  else if(k==='⌫')expr=expr.replace(/(sin\(|cos\(|tan\(|log\(|ln\(|√\(|Ans|.)$/,'');
  else if(k==='DEG'||k==='RAD'){deg=!deg;calc.querySelector('[data-k]').textContent=deg?'DEG':'RAD'}
  else if(k==='='){const v=value();if(v!==null){ans=v;expr=String(v)}}
  else if(['sin','cos','tan','log','ln','√'].includes(k))expr+=k+'(';
  else if(k==='±')expr=`−(${expr})`;
  else if(k==='1/x')expr=`1÷(${expr})`;
  else expr+={'x²':'^2','xʸ':'^',EXP:'e+'}[k]||k;
  const v=value();out.textContent=(expr||'0')+'\n= '+(expr===''?0:v===null?'…':v);
}
root.addEventListener('mousedown',e=>e.preventDefault());
root.addEventListener('click',e=>{
  const b=e.target.closest('button');if(!b)return;
  if(b.dataset.p){const p=root.children[+b.dataset.p],open=p.hidden;calc.hidden=sym.hidden=true;p.hidden=!open}
  else if(b.dataset.k)key(b.dataset.k);
  else if(field&&field.isConnected&&!field.disabled){
    field.setRangeText(b.dataset.s,field.selectionStart,field.selectionEnd,'end');
    field.dispatchEvent(new Event('input',{bubbles:true}));field.focus();
  }
});
out.style.whiteSpace='pre-line';out.textContent='0';
})();
