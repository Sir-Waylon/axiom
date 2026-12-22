/* ===== Math calculator (37.8): MathLive input + KaTeX results in a draggable panel. Loads on first open (never in the main bundle).
   MathLive (MIT) and KaTeX (MIT) are self-hosted under /app/mathlive/ and /app/katex/, so the strict Content-Security-Policy is unchanged.
   Evaluation is NOT eval: the LaTeX is converted to plain text and handed to the same safe parser as the keypad calculator (window.__calc). ===== */
(function(){
var ML='../mathlive/',KX='../katex/',panel=null,field=null,hist=[],opener=null,pos=null,useKb=false;
function el(i){return document.getElementById(i)}
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}

/* ---------- LaTeX (what MathLive gives us) -> text for the safe parser ---------- */
function conv(src){
 var ab=0,s=String(src).replace(/\\left|\\right|\\displaystyle|\\,|\\;|\\:|\\!|\\ |\\quad|\\qquad/g,' '),o='',i=0;
 function raw(){while(s[i]===' ')i++;
  if(s[i]==='{'){var d=1,j=i+1;while(j<s.length&&d){var c=s[j];if(c==='{')d++;else if(c==='}')d--;j++}var r=s.slice(i+1,j-1);i=j;return r}
  var c1=s[i++];if(c1==='\\'){var m=/^[a-zA-Z]+/.exec(s.slice(i));if(m){i+=m[0].length;return '\\'+m[0]}return '\\'+(s[i++]||'')}return c1||''}
 function arg(){return conv(raw())}
 function operand(){while(s[i]===' ')i++;if(s[i]==='('){var d=0,j=i;do{if(s[j]==='(')d++;else if(s[j]===')')d--;j++}while(j<s.length&&d);var r=conv(s.slice(i,j));i=j;return r}
  if(s[i]==='{')return '('+arg()+')';var m=/^(\d+\.?\d*|\.\d+|\\pi|[a-z])/.exec(s.slice(i));if(!m)throw 0;i+=m[0].length;return conv(m[0])}
 while(i<s.length){var c=s[i];
  if(c==='\\'){var m=/^\\([a-zA-Z]+|.)/.exec(s.slice(i)),n=m[1];i+=m[0].length;
   if(n==='frac'||n==='dfrac'||n==='tfrac'){var a=arg(),b=arg();o+='(('+a+')/('+b+'))'}
   else if(n==='sqrt'){var idx=null;if(s[i]==='['){var j2=s.indexOf(']',i);if(j2<0)throw 0;idx=conv(s.slice(i+1,j2));i=j2+1}var x=arg();o+=idx?'(('+x+')^(1/('+idx+')))':'sqrt('+x+')'}
   else if(n==='log'&&s[i]==='_'){i++;var base=arg(),op=operand();o+='(ln('+op+')/ln('+base+'))'}
   else if(n==='pi')o+='π';
   else if(n==='cdot'||n==='times')o+='*';
   else if(n==='div')o+='/';
   else if(n==='exponentialE')o+='e';
   else if(n==='arcsin')o+='asin';else if(n==='arccos')o+='acos';else if(n==='arctan')o+='atan';
   else if(n==='sin'||n==='cos'||n==='tan'||n==='sec'||n==='csc'||n==='cot'||n==='ln'||n==='log'||n==='exp')o+=n;
   else if(n==='operatorname'||n==='mathrm'||n==='text'||n==='mathit')o+=raw().replace(/^\\/,'');
   else if(n==='%')o+='%';
   else if(n==='lvert'||n==='rvert'||n==='vert'||n==='mid'){o+=(ab++%2?')':'abs(')}
   else if(n==='lbrace'||n==='rbrace'||n==='cdots'||n==='ldots')throw 0;
   else if(n==='circ'||n==='degree'){if(!window.__calcDeg())o+='*(π/180)'}
   else throw 0}
  else if(c==='^'){i++;var e=raw();if(e==='\\circ'||e==='\\degree'){if(!window.__calcDeg())o+='*(π/180)'}else o+='^('+conv(e)+')'}
  else if(c==='_'){throw 0}
  else if(c==='{'){var g=raw();o+='('+conv(g)+')'}
  else if(c==='}'||c==='&')throw 0;
  else if(c==='|'){o+=(ab++%2?')':'abs(');i++}
  else{o+=(c==='·'?'*':c);i++}}
 if(ab%2)throw 0;
 return o}
function evalLatex(l){var t=conv(l);if(!t.trim())throw 0;var v=window.__calc(t);if(!isFinite(v))throw 0;return v}
function ratio(v){if(Math.abs(v-Math.round(v))<1e-12)return null;for(var q=2;q<=1000;q++){var p=Math.round(v*q);if(Math.abs(v-p/q)<1e-11*Math.max(1,Math.abs(v)))return[p,q]}return null}
function resLatex(v,plain){var m=/^(-?[\d.]+)×10\^(.+)$/.exec(plain);var dec=m?m[1]+'\\times10^{'+m[2].replace(/[−-]/,'-')+'}':plain.replace(/[−]/,'-');
 var r=ratio(v);if(r&&Math.abs(v)<1e6){var neg=r[0]<0;return (neg?'-':'')+'\\dfrac{'+Math.abs(r[0])+'}{'+r[1]+'}='+dec}return dec}

/* ---------- KaTeX (already self-hosted; load once if the page has not) ---------- */
function loadKatex(cb){if(window.katex)return cb();
 if(!el('katexcss')){var l=document.createElement('link');l.rel='stylesheet';l.id='katexcss';l.href=KX+'katex.min.css';document.head.appendChild(l)}
 var a=document.querySelector('script[data-katex]');if(!a){a=document.createElement('script');a.async=true;a.src=KX+'katex.min.js';a.setAttribute('data-katex','1');document.head.appendChild(a)}
 a.addEventListener('load',cb);a.addEventListener('error',function(){cb()})}
function tex(node,latex){try{if(window.katex)window.katex.render(latex,node,{throwOnError:false,trust:false,strict:'ignore'});else node.textContent=latex}catch(e){node.textContent=latex}}
function loadMathLive(cb,fail){if(customElements.get('math-field'))return cb();
 var s=document.createElement('script');s.src=ML+'mathlive.min.js';s.onload=function(){var M=customElements.get('math-field');if(!M)return fail();
  try{M.fontsDirectory=ML+'fonts';M.soundsDirectory=null;M.plonkSound=null;M.keypressSound=null}catch(e){}cb()};
 s.onerror=fail;document.head.appendChild(s)}

/* ---------- panel ---------- */
var K=[ /* [label, aria, latex to insert | command, css class] */
 ['sin','sine','\\sin(#0)','f'],['cos','cosine','\\cos(#0)','f'],['tan','tangent','\\tan(#0)','f'],['ln','natural log','\\ln(#0)','f'],['log','log base 10','\\log(#0)','f'],
 ['x²','squared','^{2}','f'],['xʸ','power','^{#?}','f'],['√','square root','\\sqrt{#0}','f'],['ⁿ√','nth root','\\sqrt[#?]{#0}','f'],['|x|','absolute value','\\left|#0\\right|','f'],
 ['(','open bracket','(','f'],[')','close bracket',')','f'],['π','pi','\\pi','f'],['e','Euler e','\\exponentialE','f'],['Ans','previous answer','\\operatorname{Ans}','f'],
 ['7','7','7','n'],['8','8','8','n'],['9','9','9','n'],['÷','divide','\\div','o'],['⌫','delete','@back','o'],
 ['4','4','4','n'],['5','5','5','n'],['6','6','6','n'],['×','times','\\times','o'],['C','clear','@clear','o'],
 ['1','1','1','n'],['2','2','2','n'],['3','3','3','n'],['−','minus','-','o'],['a/b','fraction','\\frac{#@}{#?}','f'],
 ['0','0','0','n'],['.','point','.','n'],['%','percent','\\%','f'],['+','plus','+','o'],['=','equals','@eq','eq']];
function build(){
 panel=document.createElement('div');panel.className='mcalc';panel.setAttribute('role','dialog');panel.setAttribute('aria-label','Math calculator');
 panel.innerHTML='<div class="mc-hd"><button type="button" class="mc-mv" aria-label="Move the calculator. Drag it, or use the arrow keys.">'+
  '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M12 3v18M3 12h18M12 3l-3 3M12 3l3 3M12 21l-3-3M12 21l3-3M3 12l3-3M3 12l3 3M21 12l-3-3M21 12l-3 3"/></svg></button>'+
  '<b class="mc-t">Math calculator</b><button type="button" class="tg" id="mcdeg" aria-label="Angle mode"></button>'+
  '<button type="button" class="tg" id="mckb" aria-pressed="false" aria-label="Use the device keyboard">Abc</button>'+
  '<button type="button" class="tx" id="mcx" aria-label="Close calculator">×</button></div>'+
  '<div class="mc-hist" id="mchist" role="log" aria-label="History"></div>'+
  '<div class="mc-in" id="mcin"></div><div class="mc-res" id="mcres" role="status" aria-live="polite"></div>'+
  '<div class="mc-keys" id="mckeys">'+K.map(function(k,i){return '<button type="button" class="'+k[3]+'" data-i="'+i+'" aria-label="'+esc(k[1])+'">'+esc(k[0])+'</button>'}).join('')+'</div>';
 document.body.appendChild(panel);
 field=new (customElements.get('math-field'))();field.setAttribute('aria-label','Type your expression here');field.setAttribute('inputmode','none');
 el('mcin').appendChild(field);   /* attach first: MathLive options can only be set on a mounted field */
 try{field.mathVirtualKeyboardPolicy='manual';field.menuItems=[];field.smartMode=false}catch(e){}
 syncDeg();drawHist();wire()}
function syncDeg(){var b=el('mcdeg');if(b)b.textContent=window.__calcDeg()?'DEG':'RAD'}
function drawHist(){var h=el('mchist');if(!h)return;h.innerHTML='';hist.slice(-3).forEach(function(r,i){var b=document.createElement('button');b.type='button';b.className='mc-row';b.dataset.v=r.plain;b.setAttribute('aria-label','Use '+r.plain+' again');
  var a=document.createElement('span');a.className='mc-q';var c=document.createElement('span');c.className='mc-a';b.appendChild(a);b.appendChild(c);h.appendChild(b);tex(a,r.q);tex(c,'='+r.res)});h.scrollTop=h.scrollHeight;fit()}
function fit(){if(panel&&pos)requestAnimationFrame(function(){if(panel)place(pos.x,pos.y)})}
function showRes(html,bad,latex){var r=el('mcres');if(!r)return;r.classList.toggle('bad',!!bad);if(latex){r.textContent='';tex(r,latex)}else r.textContent=html;fit()}
function go(){if(!field)return;var l=field.getValue('latex');
 try{var v=evalLatex(l),plain=window.__calcFmt(v);window.__calcAns(v);var res=resLatex(v,plain);hist.push({q:l,res:res,plain:plain});if(hist.length>20)hist.shift();showRes('',false,res);drawHist();field.value=''}
 catch(e){showRes(l.trim()?'Check the expression. Is every bracket closed, and is there a number after each operator?':'Type something first.',true)}}
function key(k){var a=k[2];field.focus({preventScroll:true});
 if(a==='@back')field.executeCommand('deleteBackward');else if(a==='@clear'){field.value='';showRes('',false)}else if(a==='@eq')go();
 else field.insert(a,{focus:true,feedback:false,format:'latex',selectionMode:'placeholder'})}
function wire(){
 panel.addEventListener('pointerdown',function(e){if(e.target.closest&&e.target.closest('.mc-keys button'))e.preventDefault();},true);
 panel.addEventListener('click',function(e){   /* MathLive cancels the default focus move on pointerdown, so a click into the field while a button has focus would otherwise leave focus on the button */
  var b=e.target.closest&&e.target.closest('button');if(!b)return;
  if(b.id==='mcx'){close();return}
  if(b.id==='mcdeg'){window.__calcDeg(!window.__calcDeg());syncDeg();return}
  if(b.id==='mckb'){useKb=!useKb;b.setAttribute('aria-pressed',String(useKb));field.setAttribute('inputmode',useKb?'text':'none');field.focus();return}
  if(b.dataset.i!==undefined){window.sfx&&window.sfx('click');key(K[+b.dataset.i]);return}
  if(b.dataset.v!==undefined){field.focus({preventScroll:true});field.insert(b.dataset.v.replace(/×10\^/,'\\times10^').replace(/−/g,'-'),{focus:true,feedback:false,format:'latex'})}});
 field.addEventListener('keydown',function(e){if(e.key==='Enter'){e.preventDefault();e.stopPropagation();go()}else if(e.key==='Escape'){e.preventDefault();close()}},true);
 /* drag: the grip (and the title bar) moves the panel; arrow keys move it from the grip */
 var hd=panel.querySelector('.mc-hd'),drag=null;
 hd.addEventListener('pointerdown',function(e){if(e.target.closest('.tg,.tx'))return;var r=panel.getBoundingClientRect();drag={id:e.pointerId,dx:e.clientX-r.left,dy:e.clientY-r.top};try{hd.setPointerCapture(e.pointerId)}catch(x){}panel.classList.add('drag');e.preventDefault()});
 hd.addEventListener('pointermove',function(e){if(!drag||e.pointerId!==drag.id)return;place(e.clientX-drag.dx,e.clientY-drag.dy)});
 function end(e){if(drag&&e.pointerId===drag.id){drag=null;panel.classList.remove('drag');save()}}
 hd.addEventListener('pointerup',end);hd.addEventListener('pointercancel',end);
 panel.querySelector('.mc-mv').addEventListener('keydown',function(e){var d={ArrowLeft:[-16,0],ArrowRight:[16,0],ArrowUp:[0,-16],ArrowDown:[0,16]}[e.key];if(!d)return;e.preventDefault();var r=panel.getBoundingClientRect();place(r.left+d[0],r.top+d[1]);save()});
 window.addEventListener('resize',onResize)}
function place(x,y){var w=panel.offsetWidth,h=panel.offsetHeight,vw=document.documentElement.clientWidth,vh=window.innerHeight;
 x=Math.max(8,Math.min(x,vw-w-8));y=Math.max(8,Math.min(y,vh-h-8));panel.style.left=x+'px';panel.style.top=y+'px';pos={x:x,y:y}}
function onResize(){if(panel&&pos)place(pos.x,pos.y)}
function save(){try{localStorage.setItem('vx:mcpos',JSON.stringify(pos))}catch(e){}}
function open(btn){if(panel){field&&field.focus();return}
 opener=btn||null;
 loadMathLive(function(){loadKatex(function(){if(panel)return;build();
  var p=null;try{p=JSON.parse(localStorage.getItem('vx:mcpos')||'null')}catch(e){}
  var w=panel.offsetWidth,h=panel.offsetHeight,vw=document.documentElement.clientWidth,vh=window.innerHeight;
  place(p&&typeof p.x==='number'?p.x:vw-w-16,p&&typeof p.y==='number'?p.y:vh-h-16);
  panel.classList.add('in');var f0=field;f0.addEventListener('mount',function(){if(field===f0)f0.focus({preventScroll:true})},{once:true});f0.focus({preventScroll:true})})},
 function(){if(window.toast)window.toast('The calculator could not load. Check your connection.')});
}
function close(){if(!panel)return;window.removeEventListener('resize',onResize);panel.remove();panel=null;field=null;var o=el('tmath')||(opener&&opener.isConnected?opener:null);if(o)o.focus({preventScroll:true})}
window.__mcalc={open:open,close:close,conv:conv,evalLatex:evalLatex,isOpen:function(){return !!panel}};
})();
