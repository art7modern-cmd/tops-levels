/* مشاهد «كيف نلعب؟» المتحركة (580×350). كل لعبة 3 مشاهد بنفس ترتيب HOW */
(function(){
function c(a,x,y,w,k){return'<img class="ha '+(k||"")+'" src="ch/f3/'+a+'.webp" style="left:'+x+'px;top:'+y+'px;width:'+w+'px">'}
function ph(x,y,h,k){return'<div class="hp '+(k||"")+'" style="left:'+x+'px;top:'+y+'px"><div>'+h+'</div></div>'}
function b(x,y,t,k){return'<div class="hb '+(k||"")+'" style="left:'+x+'px;top:'+y+'px">'+t+'</div>'}
function tap(x,y,d){return'<div class="ht" style="left:'+x+'px;top:'+y+'px;animation-delay:'+(d||.7)+'s"><i></i><svg viewBox="0 0 48 60"><path d="M18 34V9a5 5 0 0 1 10 0v16l12 3q5 2 4 8l-3 14q-1 6-7 6H20q-4 0-7-4L4 39q-2-4 2-6 3-1 6 2z" fill="#fff" stroke="#162048" stroke-width="3.5" stroke-linejoin="round"/></svg></div>'}
function im(n,x,y,w,k){return'<img class="ha '+(k||"")+'" src="ch/'+n+'.webp" style="left:'+x+'px;top:'+y+'px;width:'+w+'px">'}
function tv(h,k){return'<div class="hv '+(k||"")+'">'+h+'</div>'}
var A4='<div class="h4"><u style="background:#ee2f45"></u><u style="background:#2f8ff0"></u><u style="background:#ffb71c"></u><u style="background:#27ad50"></u></div>',bt=function(t,c){return'<em style="background:'+(c||"#27ad50")+'">'+t+'</em>'},f=function(a){return'<img src="ch/f2/'+a+'.webp">'},G='<div class="hg">'+f("teta")+f("sami")+f("lulu")+f("ziad")+'</div>';
window.HSC={
q:[tv("كم رجلًا للعنكبوت؟")+c("sami",90,220,110)+c("teta",235,220,110)+c("ziad",380,220,110),ph(215,20,A4)+tap(330,95),c("lulu",110,150,150,"hj")+c("jiddo",330,150,150)+b(120,70,"+1000","hn")+b(350,95,"+600","hn")],
g:[tv('<img class="hblur" src="../img/dish/kabsa.webp">',"big"),tv('<img class="hclr" src="../img/dish/kabsa.webp">',"big"),ph(215,20,A4)+tap(330,95)],
s:[im("r_s",190,50,210,"hw")+c("lulu",20,200,120)+c("dad",440,200,120),c("mom",200,120,180)+b(60,60,"كلب؟")+b(390,60,"قطار؟"),ph(215,20,A4)+tap(330,95)],
l:[ph(30,30,"<b>بيتزا</b>")+ph(215,30,"<b>بيتزا</b>")+ph(400,30,'<img src="ch/r_l.webp">',"hw"),c("tops",30,170,140)+c("teta",220,170,140)+c("sami",410,170,140)+b(45,90,"لذيذة","h1")+b(235,90,"ساخنة","h2")+b(410,90,"أممم…","h3"),ph(120,20,G)+tap(155,150)+im("r_l",370,100,170,"hj")],
t:[c("ziad",30,130,120)+c("lulu",140,130,120)+c("dad",320,130,120)+c("teta",430,130,120)+b(70,70,"الأحمر","rd")+b(370,70,"الأزرق","bl"),ph(215,20,'<span class="hbig"></span>')+tap(300,120,.2),'<div class="hrope"><s></s><img src="rp/ziad.webp" style="left:60px;transform:scaleX(-1)"><img src="rp/tops.webp" style="right:60px"></div>'],
m:[tv("من ينام أول واحد في السهرة؟")+c("jiddo",90,220,110)+c("mom",235,220,110)+c("sami",380,220,110),ph(215,20,G)+tap(255,85),c("jiddo",205,130,180,"hj")+im("crown",240,40,110)+b(60,200,"أنا؟!")],
a:[ph(330,30,"<small>كلمتك السرية</small><b>قرد</b>")+c("tops",90,130,190),c("tops",190,120,200,"hm")+'<div class="hno">'+im("i_snd",0,0,64)+'</div>',c("lulu",30,170,150)+b(60,80,"قرد!","h1")+c("dad",190,200,110)+ph(380,20,'<div class="hg">'+f("lulu")+f("dad")+'</div>')+tap(480,95,1.1)],
n:[tv("كم عظمة في جسم الإنسان؟")+c("ziad",90,220,110)+c("mom",235,220,110)+c("uncle",380,220,110),ph(215,20,'<b dir="ltr">180</b>'+bt("تم"))+tap(300,170),b(215,20,"الجواب: 206","hn")+c("ziad",60,140,130,"hj")+c("mom",225,140,130)+c("uncle",390,140,130)+b(80,285,"200","bl")+b(255,285,"90","bl")+b(415,285,"900","bl")+im("crown",85,100,80)],
b:[tv("النوع: <u>فاكهة</u>","sm")+c("teta",50,140,110)+ph(225,95,'<img src="ch/r_b.webp">',"hw")+c("lulu",430,140,110),c("sami",60,140,190)+b(260,110,"تفاح!","h1 xl")+im("r_b",330,210,120,"hw"),c("sami",20,190,140)+c("lulu",430,190,140)+ph(230,10,'<img src="ch/r_b.webp" style="width:92px">'+bt("مرّرها!"))+tap(315,150,.4)+im("r_b",60,150,80,"hfly")],
d:[ph(30,30,"<small>ارسم</small><b>بطة</b>")+ph(215,30,"<small>ارسم</small><b>بطة</b>")+ph(400,30,"<small>ارسم</small><b>بطة</b>"),ph(215,20,'<svg class="hdr" viewBox="0 0 120 150"><path d="M20 90q0 40 42 40t44-34l-18 6q-6-22-26-20-2-6 4-14 8-22-14-28t-24 16l-16 8 18 6q6 6 2 18z" fill="none" stroke="#ff8a1f" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>')+tap(300,150),ph(120,20,G)+tap(155,85)+im("cup",380,80,150,"hj")]}
})();
