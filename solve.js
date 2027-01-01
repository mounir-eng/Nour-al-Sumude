/* صفحة التمارين المرتبة: خطوة واحدة في كل مرة */
(()=>{
'use strict';
const D=window.SOLVE_DATA,app=document.getElementById('solveApp');
if(!D||!app){if(app)app.textContent='تعذر تحميل التمارين.';return}
const KEY='samed-solve-'+D.id,PKEY='samed-offline-progress-v1';
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))||d}catch(_){return d}};
const write=(k,v)=>{try{localStorage.setItem(k,JSON.stringify(v))}catch(_){}};
const Qs=D.questions,HUB=D.hub||'physics-hub.html';
let S=read(KEY,null);
if(!S){
 S={q:0,done:{}};
 /* نقل تقدم الصفحة القديمة: السؤال المكتمل يبقى مكتملًا */
 const old=(read('samed-unit-state-'+D.id,{})||{}).done||{};
 Qs.forEach(q=>{if(Object.keys(old).filter(k=>old[k]&&k.startsWith(q.id+':')).length>=q.old)S.done[q.id]=q.steps.length});
}
S.q=Math.max(0,Math.min(Qs.length-1,S.q|0));
const total=Qs.reduce((n,q)=>n+q.steps.length,0);
const doneOf=q=>Math.min(q.steps.length,S.done[q.id]|0);
let ui={msg:'',ok:false,hint:false,value:'',wrong:-1};

const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const subs=s=>s.replace(/_\{([^{}]+)\}/g,'<sub>$1</sub>').replace(/_([A-Za-z0-9])/g,'<sub>$1</sub>');
const arabic=s=>/[\u0600-\u06FF]/.test(s);
/* نص عربي: نعزل المقاطع اللاتينية والأرقام حتى لا ينقلب ترتيبها */
const prose=v=>subs(esc(String(v??'').replace(/(\d) (?=(?:m\/s|kg|km|N|J|s\b|m\b))/g,'$1\u00a0')).replace(/(?:[−+\-|(√½¾⅔∞]\s?)*[A-Za-z0-9Δ-ωΣℓ½¾⅔](?:(?:[^\u0600-\u06FF.]|\.(?=\d))*[A-Za-z0-9Δ-ωΣℓ²³¹⁰⁴-⁹½¾⅔₀-ₜ∞)|%}])?/g,m=>/^(amp|lt|gt|quot|#39)$/.test(m)?m:'<bdi dir="ltr">'+m+'</bdi>'));
/* معادلة: تُعرض من اليسار إلى اليمين */
const math=v=>{const s=String(v??'');if(s[0]==='§')return '<bdi dir="rtl" class="eqr">'+subs(esc(s.slice(1)))+'</bdi>';return arabic(s.replace(/_\{[^{}]*\}/g,''))?prose(s):'<bdi dir="ltr" class="eq">'+subs(esc(s))+'</bdi>'};

function parse(text){
 let t=String(text||'').replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[−–—]/g,'-').replace(/[٫،,]/g,'.').replace(/\s+/g,'').replace(/[×xX*]10\^?(-?\d+)/,'e$1');
 const m=t.match(/^([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?)(?:\/([+-]?\d+(?:\.\d+)?))?/i);
 if(!m)return null;
 const n=Number(m[1])/(m[2]?Number(m[2]):1);
 return Number.isFinite(n)?n:null;
}
// الوحدة مثل «×10⁻¹⁹ J»: نقبل العدد وحده، ونقبل كتابته كاملًا مع قوة العشرة
function mantissa(v,s){
 const m=/^×10(⁻?[⁰¹²³⁴-⁹]+)/.exec(s.u||'');
 if(!m||!v||!s.a)return v;
 const k=Number([...m[1]].map(c=>c==='⁻'?'-':'⁰¹²³⁴⁵⁶⁷⁸⁹'.indexOf(c)).join(''));
 return Math.abs(Math.log10(Math.abs(v))-Math.log10(Math.abs(s.a))-k)<0.5?v/10**k:v;
}
const tolerance=s=>s.tol??Math.max(Math.abs(s.a)*0.01,0.001);

function save(){
 write(KEY,S);
 const done=Qs.reduce((n,q)=>n+doneOf(q),0),all=read(PKEY,{});
 all[D.id]={percent:Math.round(done*100/total),done,total,at:new Date().toISOString(),version:D.version};
 write(PKEY,all);
}
function advance(){const q=Qs[S.q];S.done[q.id]=doneOf(q)+1;ui={msg:'',ok:false,hint:false,value:'',wrong:-1};save();render('current')}
function go(i){S.q=i;ui={msg:'',ok:false,hint:false,value:'',wrong:-1};save();render('top')}

function solved(s,i){
 const body=s.c?`<p class="ans">✓ ${math(s.c[s.k])}</p><p class="why">${prose(s.why)}</p>`:`<div class="lines">${s.sol.map(x=>`<div>${math(x)}</div>`).join('')}</div>`;
 return `<li class="step done"><span class="dot">✓</span><div><h3>${prose(s.q)}</h3>${body}</div></li>`;
}
function current(s,i){
 const law=s.law?`<div class="law"><span>نستعمل</span>${math(s.law)}</div>`:'';
 const body=s.c
  ?`<div class="choices">${s.c.map((c,j)=>`<button type="button" class="choice ${ui.wrong===j?'bad':''}" data-c="${j}">${math(c)}</button>`).join('')}</div>`
  :`<form id="answer" autocomplete="off"><label for="val">اكتب الناتج</label><div class="input-row"><button type="button" id="sign" aria-label="تغيير الإشارة">±</button><input id="val" dir="ltr" inputmode="decimal" value="${esc(ui.value)}">${s.u?`<bdi dir="ltr" class="unit">${esc(s.u)}</bdi>`:''}</div><button type="submit" class="primary">تحقق</button></form>`;
 const msg=ui.msg?`<p class="msg ${ui.ok?'ok':'no'}" role="status">${prose(ui.msg)}</p>`:'';
 const help=s.c?'':`<div class="help"><button type="button" id="hint">💡 تلميح</button><button type="button" id="reveal">أرني الحل</button></div>${ui.hint?`<p class="hint">${prose(s.hint)}</p>`:''}`;
 return `<li class="step now" id="current"><span class="dot">${i+1}</span><div><h3>${prose(s.q)}</h3>${law}${body}${msg}${help}</div></li>`;
}
function render(scroll){
 const q=Qs[S.q],n=doneOf(q),finished=n>=q.steps.length,done=Qs.reduce((a,x)=>a+doneOf(x),0),pct=Math.round(done*100/total),left=q.steps.length-n-1;
 const chips=Qs.map((x,i)=>`<button type="button" class="chip ${i===S.q?'on':''} ${doneOf(x)>=x.steps.length?'ok':''}" data-q="${i}" aria-label="${esc(x.title)}">${doneOf(x)>=x.steps.length?'✓':D.first+i}</button>`).join('');
 const figure=q.figure?`<figure><img src="${esc(q.figure)}" alt="${esc(q.cap||'رسم التمرين')}">${q.cap?`<figcaption>${prose(q.cap)}</figcaption>`:''}</figure>`:'';
 const ask=q.ask.length?`<div class="ask"><b>المطلوب</b><ul>${q.ask.map(a=>`<li>${prose(a)}</li>`).join('')}</ul></div>`:'';
 const steps=q.steps.slice(0,n).map(solved).join('')+(finished?'':current(q.steps[n],n));
 const end=finished?`<section class="card end"><h3>الخلاصة</h3><p>${prose(q.end)}</p><div class="end-actions">${S.q<Qs.length-1?`<button type="button" class="primary" id="nextQ">التالي ←</button>`:`<a class="primary" href="${HUB}">العودة إلى الوحدة</a>`}<button type="button" id="again">أعد الحل</button></div></section>`:left>0?`<p class="left">بعد هذه الخطوة: ${left===1?'خطوة واحدة':left===2?'خطوتان':left+' خطوات'}</p>`:'';
 app.innerHTML=`<header class="bar"><a href="${HUB}">→ الوحدة</a><h1>${esc(D.title)}</h1><b dir="ltr">${pct}%</b></header><div class="track"><i style="width:${pct}%"></i></div>
 ${D.note?`<p class="src">${prose(D.note)}</p>`:''}
 <nav class="chips" aria-label="اختر التمرين">${chips}</nav>
 <section class="card problem"><h2>${prose(q.title)}</h2><p>${prose(q.text)}</p>${figure}${ask}</section>
 <details class="laws"><summary>📐 القوانين</summary>${D.laws.map(l=>`<div><span>${esc(l[0])}</span>${math(l[1])}</div>`).join('')}</details>
 <ol class="steps">${steps}</ol>${end}`;
 app.querySelectorAll('[data-q]').forEach(b=>b.onclick=()=>go(+b.dataset.q));
 const on=(id,fn)=>{const el=document.getElementById(id);if(el)el.onclick=fn};
 on('nextQ',()=>go(S.q+1));
 on('again',()=>{delete S.done[q.id];go(S.q)});
 if(!finished){
  const s=q.steps[n],input=document.getElementById('val');
  app.querySelectorAll('[data-c]').forEach(b=>b.onclick=()=>{const j=+b.dataset.c;if(j===s.k)return advance();ui.wrong=j;ui.ok=false;ui.msg='ليست هذه. فكّر مرة أخرى.';render()});
  on('hint',()=>{ui.value=input.value;ui.hint=!ui.hint;render()});
  on('reveal',advance);
  on('sign',()=>{input.value=/^\s*[-−]/.test(input.value)?input.value.replace(/^\s*[-−]/,''):'-'+input.value;input.focus()});
  const form=document.getElementById('answer');
  if(form)form.onsubmit=e=>{e.preventDefault();ui.value=input.value;const v=mantissa(parse(input.value),s);
   if(v===null)ui.msg='اكتب رقمًا.';
   else if(Math.abs(v-s.a)<=tolerance(s))return advance();
   else if(s.a&&Math.abs(v+s.a)<=tolerance(s))ui.msg='العدد صحيح، لكن راجع الإشارة.';
   else ui.msg='غير صحيح بعد. جرّب التلميح.';
   ui.ok=false;render();const again=document.getElementById('val');again.focus()};
 }
 const active=app.querySelector('.chip.on'),nav=app.querySelector('.chips');
 if(active){const a=active.getBoundingClientRect(),r=nav.getBoundingClientRect();nav.scrollLeft+=a.left-r.left-(r.width-a.width)/2}
 if(scroll==='top')scrollTo(0,0);
 if(scroll==='current'){const el=document.getElementById('current')||app.querySelector('.end');if(el)el.scrollIntoView({block:'center',behavior:'smooth'})}
}
save();render();
})();
