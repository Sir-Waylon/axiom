/* ===== reference tools (formula sheet + unit circle). Loaded on demand, not with the app. Native SVG, no libraries. ===== */
(function(){
var SHEETS={
geometry:[['Triangles','Angle sum = 180°. Polygon angle sum = (n − 2) × 180°.'],['Pythagorean theorem','a² + b² = c²'],['Special triangles','45°–45°–90°: 1 : 1 : √2.  30°–60°–90°: 1 : √3 : 2.'],['Distance','d = √((x₂ − x₁)² + (y₂ − y₁)²)'],['Midpoint and slope','((x₁ + x₂)/2, (y₁ + y₂)/2)  and  m = (y₂ − y₁)/(x₂ − x₁)'],['Area','Triangle ½bh.  Trapezoid ½(b₁ + b₂)h.  Circle πr².'],['Circle','Circumference 2πr.  Arc length (θ/360°) × 2πr.  Inscribed angle = ½ its arc.'],['Volume','Prism Bh.  Cylinder πr²h.  Cone ⅓πr²h.  Sphere ⁴⁄₃πr³.'],['Similar figures','Scale factor k: lengths × k, areas × k², volumes × k³.'],['Transformations','Across x-axis (x, −y).  Across y-axis (−x, y).  Across y = x (y, x).  Rotate 90° CCW (−y, x).']],
algebra2:[['Quadratic formula','x = (−b ± √(b² − 4ac)) ÷ 2a.  Discriminant b² − 4ac.'],['Vertex form','y = a(x − h)² + k, vertex (h, k).'],['Function shifts','f(x − h) + k: right h, up k.  −f(x): across the x-axis.  f(−x): across the y-axis.'],['Exponents','aᵐ·aⁿ = aᵐ⁺ⁿ.  aᵐ ÷ aⁿ = aᵐ⁻ⁿ.  (aᵐ)ⁿ = aᵐⁿ.  a⁻ⁿ = 1/aⁿ.'],['Logarithms','log(xy) = log x + log y.  log(x/y) = log x − log y.  log(xⁿ) = n log x.  Change of base: logᵦ x = ln x ÷ ln b.'],['Arithmetic sequence','aₙ = a₁ + (n − 1)d.  Sₙ = n(a₁ + aₙ) ÷ 2.'],['Geometric sequence','aₙ = a₁ · rⁿ⁻¹.  Sₙ = a₁(1 − rⁿ) ÷ (1 − r).'],['Circle','(x − h)² + (y − k)² = r².'],['Complex numbers','i² = −1.']],
trig:[['Right triangle','sin = opposite ÷ hypotenuse.  cos = adjacent ÷ hypotenuse.  tan = opposite ÷ adjacent.'],['Unit circle','Point at angle θ is (cos θ, sin θ).  sin² θ + cos² θ = 1.'],['Quotient','tan θ = sin θ ÷ cos θ.'],['Degrees and radians','radians = degrees × π/180.  degrees = radians × 180/π.'],['Law of sines','a ÷ sin A = b ÷ sin B = c ÷ sin C.'],['Law of cosines','c² = a² + b² − 2ab cos C.'],['Sine wave','y = A sin(B(x − C)) + D: amplitude |A|, period 2π ÷ B, shift C, midline y = D.']]};
var RC=['1','\u221a3/2','\u221a2/2','1/2','0'],RS=['0','1/2','\u221a2/2','\u221a3/2','1'],REF=[0,30,45,60,90];
function gcd(a,b){return b?gcd(b,a%b):a}
function rad(d){if(!d)return '0';var g=gcd(d,180),n=d/g,m=180/g;return (n===1?'':n)+'\u03c0'+(m===1?'':'/'+m)}
function neg(s){return s==='0'?'0':'\u2212'+s}
function rows(){var o=[];for(var d=0;d<360;d+=15){if(d%30&&d%45)continue;var r=d%180,q=Math.floor(d/90),ra=q%2?180-(d%180):d%180;if(d%180>90)ra=180-d%180;ra=d%90===0?(d%180===0?0:90):((d%180<90)?d%180:180-d%180);
 var i=REF.indexOf(ra);if(i<0)continue;var c=RC[i],s=RS[i];
 if(d>90&&d<270)c=neg(c);if(d>180)s=neg(s);o.push({d:d,r:rad(d),c:c,s:s})}return o}
function circle(R){var cx=130,cy=130,r=96,s='<svg viewBox="0 0 260 260" width="260" height="260" class="refsvg" role="img" aria-label="Unit circle with exact cosine and sine values at the special angles" fill="none" stroke="#111" stroke-width="1.5" font-family="Arial,sans-serif" font-size="9">';
 s+='<line x1="28" y1="130" x2="232" y2="130"/><line x1="130" y1="28" x2="130" y2="232"/><circle cx="130" cy="130" r="96"/>';
 R.forEach(function(p){var a=p.d*Math.PI/180,x=cx+r*Math.cos(a),y=cy-r*Math.sin(a),lx=cx+(r+17)*Math.cos(a),ly=cy-(r+17)*Math.sin(a);
  s+='<circle cx="'+x.toFixed(1)+'" cy="'+y.toFixed(1)+'" r="3" fill="#2b3ed6" stroke="none"/><text x="'+lx.toFixed(1)+'" y="'+(ly+3).toFixed(1)+'" text-anchor="middle" fill="#111" stroke="none">'+p.d+'\u00b0</text>'});
 return s+'</svg>'}
function sheet(t){return '<dl class="refdl">'+SHEETS[t].map(function(x){return '<dt>'+x[0]+'</dt><dd>'+x[1]+'</dd>'}).join('')+'</dl>'}
var cache={};
window.__ref={SHEETS:SHEETS,rows:rows,
 html:function(track,tab){var k=track+'|'+tab;if(cache[k])return cache[k];var h;
  if(tab==='circle'){var R=rows();h='<div class="figw refw">'+circle(R)+'</div><table class="reft"><caption class="small mute">Angle, radians, (cos, sin)</caption><tbody>'+R.map(function(p){return '<tr><th scope="row">'+p.d+'\u00b0</th><td>'+p.r+'</td><td>('+p.c+', '+p.s+')</td></tr>'}).join('')+'</tbody></table>'}
  else h=sheet(SHEETS[track]?track:'geometry');
  return cache[k]=h}};
})();
