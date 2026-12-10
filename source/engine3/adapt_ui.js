/* ===== readiness card on the Learn / Today screen. Loaded after today.js so it wraps the final view ===== */
(function(){
if(!window.__axReadiness)return;
var _vl=viewLearn;viewLearn=function(){var h=_vl.apply(this,arguments),c=window.__axReadiness();
 if(!c)return h;
 var i=h.indexOf('<button class="card prc"');            /* Today screen: just above the Practice card */
 if(i<0)i=h.indexOf('<div class="cont">');                /* older Learn screen */
 return i<0?h+c:h.slice(0,i)+c+h.slice(i)};
})();
