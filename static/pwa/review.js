(()=>{
'use strict';
const C=window.REVIEW_COURSE,app=document.getElementById('reviewApp');
const MOMENTUM='physics12-review-momentum',ELECTRIC='physics12-review-electric',CHEM='chemistry12-review-unit1',ACIDS='chemistry12-review-acids';
const DIRECT=C.id===MOMENTUM||C.id===ELECTRIC||C.id===CHEM||C.id===ACIDS;
if(!C||!app){if(app)app.textContent='تعذر تحميل محتوى المراجعة.';return}
app.classList.remove('rv-loading');
const STAGE=DIRECT?'فهم الدرس':'مراجعة الوحدة';
if(DIRECT)document.body.classList.add('rv-direct');
document.body.dataset.theme=C.theme;
const STATE_KEY='samed-review-state-'+C.id,PROGRESS_KEY='samed-offline-progress-v1';
const esc=v=>String(v??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
const subx=s=>s.replace(/_\{?([A-Za-z]+|[0-9])\}?/g,'<sub>$1</sub>');
function mixed(value){
 const text=String(value??''),parts=[];let buf='',arabic=null;
 for(const ch of text){const isArabic=/[\u0600-\u06ff]/.test(ch);if(arabic===null||isArabic===arabic){buf+=ch;arabic=isArabic}else{parts.push(buf);buf=ch;arabic=isArabic}}if(buf)parts.push(buf);
 return parts.map(part=>{if(/[\u0600-\u06ff]/.test(part)||!/[A-Za-z0-9\u0370-\u03ff\u2070-\u209f↑↓∞]/.test(part))return esc(part);const m=part.match(/^([\s:;,]*)(.*?)([\s.,;:!?]*)$/s);if(!m)return esc(part);return esc(m[1])+(m[2]?`<bdi class="rv-ltr" dir="ltr">${subx(esc(m[2]))}</bdi>`:'')+esc(m[3])}).join('')
}
const read=(k,d)=>{try{return JSON.parse(localStorage.getItem(k))||d}catch(_){return d}};
const save=(k,v)=>localStorage.setItem(k,JSON.stringify(v));
let S=read(STATE_KEY,{active:0,lessons:{}});if(!S||typeof S!=='object')S={active:0,lessons:{}};S.lessons=S.lessons||{};
function ls(id){return S.lessons[id]||(S.lessons[id]={exampleOk:false,checkpointOk:false,complete:false,attempts:0,values:{},choice:''})}
function parseNumber(value){
 let t=String(value??'').trim();if(!t)return null;
 t=t.replace(/[٠-٩]/g,d=>'٠١٢٣٤٥٦٧٨٩'.indexOf(d)).replace(/[۰-۹]/g,d=>'۰۱۲۳۴۵۶۷۸۹'.indexOf(d)).replace(/−/g,'-').replace(/[٫،,]/g,'.').replace(/\s+/g,'');
 t=t.replace(/([+-]?(?:\d+(?:\.\d*)?|\.\d+))[×*]10\^?([+-]?\d+)/i,'$1e$2');
 const n=Number(t);return Number.isFinite(n)?n:null;
}
function near(actual,expected,tol){if(actual===null)return false;const t=(tol===undefined||tol===null)?Math.max(Math.abs(expected)*.005,expected===0?1e-9:1e-40):Number(tol);return Math.abs(actual-expected)<=t}
function progress(){const done=C.lessons.filter(l=>ls(l.id).complete).length,pct=Math.round(done*100/C.lessons.length);const all=read(PROGRESS_KEY,{});all[C.id]={percent:pct,completed:done,total:C.lessons.length,updatedAt:new Date().toISOString()};save(PROGRESS_KEY,all);return {done,pct}}
function visual(kind){if(C.visuals&&C.visuals[kind])return C.visuals[kind];const m={
 momentum:'<div><div class="viz-row"><span class="viz-big">🚚</span><span class="viz-arrow">────▶</span></div><div class="viz-row"><span class="viz-label"><bdi class="rv-ltr" dir="ltr">m</bdi> كبير</span><span class="viz-label">v</span><span class="viz-label">P = mv</span></div><div class="viz-caption">الكتلة والسرعة معًا تحددان الزخم</div></div>',
 delta:'<div><div class="viz-row"><span class="viz-arrow">vᵢ ───▶</span><span class="viz-big">⚽</span><span class="viz-arrow">◀── v<sub>f</sub></span></div><div class="viz-caption">ارسم الاتجاهين قبل كتابة <bdi class="rv-ltr" dir="ltr">v<sub>f</sub> − v<sub>i</sub></bdi></div></div>',
 impulse:'<div><div class="viz-row"><span class="viz-big">🦶</span><span class="viz-arrow">F × Δt ───▶</span><span class="viz-big">⚽</span></div><div class="viz-caption">القوة والزمن يصنعان الدفع معًا</div></div>',
 graph:'<div><div class="viz-graph"></div><div class="viz-caption">المساحة تحت منحنى <bdi class="rv-ltr" dir="ltr">F–t</bdi> هي الدفع</div></div>',
 safety:'<div><div class="viz-row"><span class="viz-label"><bdi class="rv-ltr" dir="ltr">Δt</bdi> صغير → <bdi class="rv-ltr" dir="ltr">|F|</bdi> كبير</span><span class="viz-big">💥</span></div><div class="viz-row"><span class="viz-label"><bdi class="rv-ltr" dir="ltr">Δt</bdi> أكبر → <bdi class="rv-ltr" dir="ltr">|F|</bdi> أصغر</span><span class="viz-big">🛡️</span></div></div>',
 conservation:'<div><div class="viz-row"><span class="viz-big">🛶</span><span class="viz-arrow">◀── P₂</span><span class="viz-arrow">P₁ ──▶</span><span class="viz-big">📦</span></div><div class="viz-caption"><bdi class="rv-ltr" dir="ltr">P₁ + P₂ = 0</bdi> عندما بدأ النظام ساكنًا</div></div>',
 energy:'<div><div class="viz-row"><span class="viz-label"><bdi class="rv-ltr" dir="ltr">P = mv</bdi> (متجه)</span><span class="viz-big">≠</span><span class="viz-label"><bdi class="rv-ltr" dir="ltr">K = ½mv²</bdi> (قياسي)</span></div><div class="viz-caption">قد يحفظ الزخم بينما تتحول الطاقة الحركية</div></div>',
 wave:'<div><div class="viz-wave">∿∿∿∿∿</div><div class="viz-row"><span class="viz-label"><bdi class="rv-ltr" dir="ltr">λ</bdi> كبير</span><span class="viz-label"><bdi class="rv-ltr" dir="ltr">ν</bdi> صغير</span></div><div class="viz-caption"><bdi class="rv-ltr" dir="ltr">c = λν</bdi> ثابتة في الفراغ</div></div>',
 photon:'<div><div class="viz-row"><span class="viz-big">✨</span><span class="viz-arrow">E = hν</span><span class="viz-big">✨✨✨</span></div><div class="viz-caption">تردد أعلى يعني فوتونًا أعلى طاقة</div></div>',
 levels:'<div class="viz-stack"><div class="viz-level hot"><span>n = 4</span></div><div class="viz-level"><span>n = 3</span></div><div class="viz-level"><span>n = 2</span></div><div class="viz-level"><span>n = 1</span></div><div class="viz-caption">طاقات مسموحة منفصلة مثل درجات السلم</div></div>',
 transition:'<div class="viz-stack"><div class="viz-level hot"><span>n = 3</span></div><div class="viz-row"><span class="viz-arrow">↓ فوتون</span></div><div class="viz-level"><span>n = 2</span></div><div class="viz-caption">فرق الطاقة يخرج في فوتون محدد</div></div>',
 orbitals:'<div><div class="viz-boxes"><span class="viz-box">−2</span><span class="viz-box">−1</span><span class="viz-box">0</span><span class="viz-box">+1</span><span class="viz-box">+2</span></div><div class="viz-caption">لـ <bdi class="rv-ltr" dir="ltr">d</bdi> حيث <bdi class="rv-ltr" dir="ltr">ℓ = 2</bdi> توجد خمس قيم لـ <bdi class="rv-ltr" dir="ltr">mₗ</bdi></div></div>',
 shells:'<div><div class="viz-row"><span class="viz-big">◎</span><span class="viz-label"><bdi class="rv-ltr" dir="ltr">n²</bdi> أفلاك</span><span class="viz-label"><bdi class="rv-ltr" dir="ltr">2n²</bdi> إلكترونات</span></div><div class="viz-caption">كل فلك يسع إلكترونين كحد أقصى</div></div>',
 configuration:'<div><div class="viz-boxes"><span class="viz-box">↑↓</span><span class="viz-box">↑</span><span class="viz-box">↑</span><span class="viz-box">↑</span></div><div class="viz-caption">أوفباو يرتب، باولي يزاوج، هوند يوزع فرادى</div></div>',
 magnetism:'<div><div class="viz-boxes"><span class="viz-box">↑↓</span><span class="viz-box">↑</span><span class="viz-box">↑</span><span class="viz-box">↑</span><span class="viz-box">↑</span></div><div class="viz-caption"><bdi class="rv-ltr" dir="ltr">d⁶</bdi>: أربعة أسهم مفردة → بارامغناطيسية</div></div>'};return '<div class="rv-visual">'+(m[kind]||'<div class="viz-caption">نموذج المفهوم</div>')+'</div>'}
const VIDEO_HEADING='\u0641\u064a\u062f\u064a\u0648\u0647\u0627\u062a \u0634\u0631\u062d \u0627\u0644\u0648\u062d\u062f\u0629';
function ytId(u){var m=String(u||'').match(/[?&]v=([A-Za-z0-9_-]{6,})/);return m?m[1]:''}
function videosHtml(){
 var vs=(C.videos||[]);if(!vs.length)return '';
 var act=Math.max(0,Math.min(vs.length-1,Number(S.video)||0));S.video=act;
 var tabs=vs.map(function(v,i){return '<button class="rv-vtab'+(i===act?' active':'')+'" data-video="'+i+'">'+mixed(v.title)+'</button>'}).join('');
 var v=vs[act],id=ytId(v.url);
 var frame=id?'<div class="rv-vframe"><iframe src="https://www.youtube-nocookie.com/embed/'+esc(id)+'" title="'+esc(v.title)+'" loading="lazy" allowfullscreen allow="accelerometer;autoplay;clipboard-write;encrypted-media;gyroscope;picture-in-picture" referrerpolicy="strict-origin-when-cross-origin" frameborder="0"></iframe></div>':'';
 return '<section class="rv-videos"><div class="rv-map-head"><h2>\ud83c\udfa5 '+VIDEO_HEADING+'</h2><small>\u064a\u062d\u062a\u0627\u062c \u0627\u0644\u062a\u0634\u063a\u064a\u0644 \u0627\u062a\u0635\u0627\u0644\u0627\u064b \u0628\u0627\u0644\u0625\u0646\u062a\u0631\u0646\u062a</small></div>'+(vs.length>1?'<nav class="rv-vtabs">'+tabs+'</nav>':'')+frame+'<a class="rv-vlink" href="'+esc(v.url)+'" target="_blank" rel="noopener">\u0641\u062a\u062d \u0639\u0644\u0649 \u064a\u0648\u062a\u064a\u0648\u0628 \u2197</a></section>';
}
const LAB={pr1:[1],pr2:[3],pr3:[2],pr4:[2],pr5:[3],pr6:[4,5],pr7:[6]};
const LAB_NAMES=['الزخم الخطي','الدفع','نظرية الدفع والزخم','حفظ الزخم','التصادم','أنواع التصادمات'];
function labHtml(id){
 let frames=[];
 if(C.id===MOMENTUM&&LAB[id])frames=LAB[id].map(n=>[`activity-momentum-${n}.html`,LAB_NAMES[n-1]]);
 const at=C.lessons.findIndex(l=>l.id===id);
 if(C.id===ELECTRIC&&at>=0)frames=[[`electric-lab.html#${at+1}`,C.lessons[at].title]];
 if((C.id===CHEM||C.id===ACIDS)&&at>=0)frames=[[`chemistry-lab.html#${at+1}`,C.lessons[at].title]];
 if(!frames.length)return '';
 return '<section class="rv-card rv-lab" data-lesson="'+id+'"><h3>🧪 '+(C.id===MOMENTUM?'التجربة':'التجارب')+'</h3>'+frames.map(f=>`<iframe class="rv-lab-frame" title="${esc(f[1])}" src="${f[0]}"></iframe>`).join('')+'</section>';
}
addEventListener('message',e=>{if(!e.data||!e.data.samedLab)return;document.querySelectorAll('.rv-lab-frame').forEach(f=>{if(f.contentWindow===e.source)f.style.height=Math.min(1600,Math.max(320,Number(e.data.height)||0))+'px'})});
// نعيد رسم الدرس دون تحريك التجربة من مكانها، حتى لا تبدأ من جديد عند الضغط على «تحقق»
function paint(html,id){
 const lab=app.querySelector('.rv-lab');
 if(!lab||lab.dataset.lesson!==id){app.innerHTML=html;return}
 const next=document.createElement('div');next.innerHTML=html;
 (function morph(o,n){
  if(o===lab)return;
  const oc=[...o.children],nc=[...n.children];
  const keep=oc.find(c=>c===lab||c.contains(lab)),at=nc.findIndex(c=>c.matches('.rv-lab')||c.querySelector('.rv-lab'));
  oc.forEach(c=>{if(c!==keep)c.remove()});
  nc.slice(0,at).forEach(c=>o.insertBefore(c,keep));
  nc.slice(at+1).forEach(c=>o.appendChild(c));
  morph(keep,nc[at]);
 })(app,next);
}
function askPrereq(){
 if(!DIRECT)return;
 const KEY='samed-prereq-answer-'+C.id;
 if(read(KEY,null)||Object.values(S.lessons).some(s=>s.complete||s.attempts||s.choice))return;
 const box=document.createElement('div');box.className='rv-ask';
 box.innerHTML='<div class="rv-ask-card" role="dialog" aria-modal="true" aria-labelledby="askTitle"><div class="rv-ask-icon">👋</div><h2 id="askTitle">هل تحتاج إلى مراجعة؟</h2><p>قبل أن تبدأ: يمكنك مراجعة الأساسيات من الصفين 10 و11.</p><button type="button" id="askYes">نعم، أراجع أولًا</button><button type="button" id="askNo">لا، أبدأ الدرس</button></div>';
 document.body.append(box);
 box.querySelector('#askYes').onclick=()=>{save(KEY,'yes');location.href=(C.theme==='physics'?'physics-foundation.html':'chemistry-foundation.html')};
 box.querySelector('#askNo').onclick=()=>{save(KEY,'no');box.remove()};
 box.querySelector('#askNo').focus();
}
function render(){
 S.active=Math.max(0,Math.min(C.lessons.length-1,Number(S.active)||0));const L=C.lessons[S.active],T=ls(L.id),P=progress();save(STATE_KEY,S);
 const map=C.lessons.map((l,i)=>{const s=ls(l.id),cl=(i===S.active?' current':'')+(s.complete?' done':'');return `<button class="${cl}" data-lesson="${i}"><b><bdi class="rv-ltr" dir="ltr">${i+1}</bdi>. ${mixed(l.title)}</b><small>${s.complete?'مكتمل ✓':i===S.active?'تدرسه الآن':'لم يبدأ'}</small></button>`}).join('');
 const points=L.key_points.map(x=>`<div class="rv-point">✓ ${mixed(x)}</div>`).join('');
 const givens=L.example.givens.map(x=>`<span>${mixed(x)}</span>`).join('');
 const plan=L.example.plan.map((x,i)=>`<div><b>${i+1}</b>${mixed(x)}</div>`).join('');
 const fields=L.example.fields.map(f=>`<div class="rv-field"><label>${mixed(f.label)} ${f.unit?'<bdi class="rv-ltr" dir="ltr">('+esc(f.unit)+')</bdi>':''}</label><input name="${esc(f.key)}" inputmode="decimal" value="${esc(T.values[f.key]||'')}" placeholder="${esc(f.placeholder||'')}"></div>`).join('');
 const solution=T.exampleOk?`<div class="rv-solution"><b>الحل</b>${L.example.solution.map(x=>`<div class="rv-solution-line">${mixed(x)}</div>`).join('')}<div class="rv-interpret">${mixed(L.example.interpretation)}</div></div>`:'';
 const exMsg=T.exampleMessage?`<div class="rv-message ${T.exampleOk?'ok':'warn'}">${mixed(T.exampleMessage)}</div>`:'';
 const cpOptions=L.checkpoint.options.map((o,i)=>`<label class="rv-option"><input type="radio" name="choice" value="${i}" ${String(T.choice)===String(i)?'checked':''}><span>${mixed(o)}</span></label>`).join('');
 const cpMsg=T.checkpointMessage?`<div class="rv-message ${T.checkpointOk?'ok':'warn'}">${mixed(T.checkpointMessage)}</div>`:'';
 const symbols=L.symbols.map(s=>`<div class="rv-symbol"><code>${subx(esc(s.symbol))}</code><span>${mixed(s.meaning)}<small>${esc(s.unit||'')}</small></span></div>`).join('');
 const complete=T.complete?'<div class="rv-complete">✓ أحسنت! أنهيت الدرس.</div>':'';
 const finish=P.done===C.lessons.length?`<section class="rv-finish"><h3>🎉 ${DIRECT?'أنهيت فهم الدرس':'اكتملت مراجعة الوحدة'}</h3><p>انتقل الآن إلى تمارين الكتاب.</p><a href="${C.theme==='physics'?'physics-textbook.html':'chemistry-textbook.html'}">المرحلة 2: تمارين الكتاب ←</a></section>`:'';
 const html=`<div class="rv-shell"><header class="rv-top"><a class="rv-back" href="${C.theme==='physics'?'physics-hub.html':'chemistry-hub.html'}">→ مسار الوحدة</a>${DIRECT?`<a class="rv-back" href="${C.theme==='physics'?'physics-foundation.html':'chemistry-foundation.html'}">🧱 مراجعة الأساسيات</a>`:''}<div class="rv-breadcrumb"><bdi class="rv-ltr" dir="ltr">1</bdi> ${DIRECT?'فهم الدرس':'مراجعة الدرس'} ← <bdi class="rv-ltr" dir="ltr">2</bdi> تمارين الكتاب ← <bdi class="rv-ltr" dir="ltr">3</bdi> تدريب إضافي</div></header><section class="rv-hero"><div class="rv-hero-copy"><span class="rv-kicker">${esc(C.icon)} ${STAGE}</span><h1>${mixed(C.title)}</h1><p>${mixed(C.subtitle)}</p><p class="rv-source">${mixed(C.source_note)}</p></div><div class="rv-progress"><div class="rv-ring" style="background:conic-gradient(#45d7bd ${P.pct}%,rgba(255,255,255,.15) 0)"><b>${P.pct}%</b></div><span>تقدمك</span><small><bdi class="rv-ltr" dir="ltr">${P.done}</bdi> من <bdi class="rv-ltr" dir="ltr">${C.lessons.length}</bdi> دروس</small></div></section><div class="rv-route"><div class="active"><b>1</b><span>افهم الدرس</span></div><div><b>2</b><span>تمارين الكتاب</span></div><div><b>3</b><span>تدريب إضافي</span></div></div><div class="rv-map-head"><h2>الدروس</h2><small>اختر أي درس</small></div><nav class="rv-map" aria-label="الدروس">${map}</nav><section class="rv-lesson-head"><span class="tag">الدرس <bdi class="rv-ltr" dir="ltr">${S.active+1}</bdi> من <bdi class="rv-ltr" dir="ltr">${C.lessons.length}</bdi></span><h2>${mixed(L.title)}</h2><p><b>ستتعلم:</b> ${mixed(L.objective)}</p></section><div class="rv-layout"><main><div class="rv-story"><b>🤔 فكّر</b><br>${mixed(L.hook)}</div>${labHtml(L.id)}<section class="rv-card"><h3>الشرح</h3>${L.explanation.map(p=>`<p class="rv-paragraph">${mixed(p)}</p>`).join('')}<div class="rv-points">${points}</div></section>${visual(L.visual)}<section class="rv-formula"><small>القانون</small><div class="rv-equation">${subx(esc(L.formula))}</div><p>${mixed(L.formula_note||'')}</p></section><section class="rv-card"><div class="rv-example-head"><div><h3>مثال: ${mixed(L.example.title)}</h3><p class="rv-example-q">${mixed(L.example.question)}</p></div><span>دورك</span></div><div class="rv-givens">${givens}</div><div class="rv-plan">${plan}</div><div class="rv-substitution">${subx(esc(L.example.substitution))}</div><form id="exampleForm"><div class="rv-fields">${fields}</div><div class="rv-field rv-result-field"><label>${mixed(L.example.result.label)} ${L.example.result.unit?'<bdi class="rv-ltr" dir="ltr">('+esc(L.example.result.unit)+')</bdi>':''}</label><input name="__result" inputmode="decimal" value="${esc(T.values.__result||'')}" placeholder="${esc(L.example.result.placeholder||'')}"></div><button class="rv-action" type="submit">تحقق</button></form>${exMsg}${solution}${!T.exampleOk&&T.attempts>=2?'<div class="rv-message warn">تلميح: ضع كل عدد مكان رمزه.</div>':''}</section><section class="rv-card rv-check"><h3>سؤال سريع</h3><p class="rv-example-q">${mixed(L.checkpoint.question)}</p><form id="checkForm"><div class="rv-options">${cpOptions}</div><button class="rv-action" type="submit">تحقق</button></form>${cpMsg}</section>${complete}</main><aside class="rv-aside"><div class="rv-support"><b>🪜 تذكّر</b><br>${mixed(L.prerequisite)}</div><section class="rv-card"><h3>الرموز</h3><div class="rv-symbols">${symbols}</div></section><div class="rv-memory"><b>🧠 احفظ</b><br>${mixed(L.memory)}</div><div class="rv-mistake"><b>⚠️ خطأ شائع</b><br>${mixed(L.mistake)}</div><button id="resetLesson" class="rv-action secondary">إعادة هذا الدرس</button></aside></div><div class="rv-nav"><button id="prevLesson" ${S.active===0?'disabled':''}>→ السابق</button><button id="nextLesson" ${S.active===C.lessons.length-1?'disabled':''}>التالي ←</button></div>${finish}</div>`;paint(html,L.id);
 bind();
}
function bind(){
 document.querySelectorAll('[data-video]').forEach(function(b){b.onclick=function(){S.video=Number(b.dataset.video);save(STATE_KEY,S);render()}});
 document.querySelectorAll('[data-lesson]').forEach(b=>b.onclick=()=>{S.active=Number(b.dataset.lesson);render();scrollTo({top:0,behavior:'smooth'})});
 document.getElementById('prevLesson').onclick=()=>{if(S.active>0){S.active--;render();scrollTo({top:0,behavior:'smooth'})}};
 document.getElementById('nextLesson').onclick=()=>{if(S.active<C.lessons.length-1){S.active++;render();scrollTo({top:0,behavior:'smooth'})}};
 document.getElementById('resetLesson').onclick=()=>{S.lessons[C.lessons[S.active].id]={exampleOk:false,checkpointOk:false,complete:false,attempts:0,values:{},choice:''};render()};
 document.getElementById('exampleForm').onsubmit=e=>{e.preventDefault();const L=C.lessons[S.active],T=ls(L.id),fd=new FormData(e.currentTarget);T.values={};for(const [k,v] of fd.entries())T.values[k]=v;T.attempts=(T.attempts||0)+1;const wrong=L.example.fields.filter(f=>!near(parseNumber(fd.get(f.key)),Number(f.answer))).map(f=>f.label);const r=L.example.result,resultOk=near(parseNumber(fd.get('__result')),Number(r.answer),r.tol);if(!wrong.length&&resultOk){T.exampleOk=true;T.exampleMessage='أحسنت، الحل صحيح.'}else{T.exampleOk=false;T.exampleMessage=wrong.length?'راجع موضع: '+wrong.join('، ')+'. طابق كل قيمة مع رمزها.':'التعويض صحيح، لكن الناتج العددي يحتاج مراجعة.'}T.complete=T.exampleOk&&T.checkpointOk;render()};
 document.getElementById('checkForm').onsubmit=e=>{e.preventDefault();const L=C.lessons[S.active],T=ls(L.id),fd=new FormData(e.currentTarget),choice=fd.get('choice');T.choice=choice===null?'':String(choice);if(choice===null){T.checkpointOk=false;T.checkpointMessage='اختر إجابة أولًا.'}else if(Number(choice)===Number(L.checkpoint.answer)){T.checkpointOk=true;T.checkpointMessage='صحيح. '+L.checkpoint.explain}else{T.checkpointOk=false;T.checkpointMessage='ليست الإجابة الصحيحة. حاول مرة أخرى.'}T.complete=T.exampleOk&&T.checkpointOk;render()};
}
render();askPrereq();
})();
