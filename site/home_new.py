# الصفحة الرئيسية الجديدة (ستايل كروت بيضا ناعمة) + صفحات «قصص توبس»
import json, html
from content import RIDDLES, FACTS, STORIES

def e(x): return html.escape(str(x), quote=True)

ICON = {
 "play": '<svg viewBox="0 0 24 24"><path d="M6 4v16l14-8z" fill="currentColor"/></svg>',
 "game": '<svg viewBox="0 0 32 32"><rect x="3" y="9" width="26" height="15" rx="7.5" fill="#fff"/><path d="M10 13.5v6M7 16.5h6" stroke="#f28c18" stroke-width="2.6" stroke-linecap="round"/><circle cx="21" cy="15" r="1.9" fill="#f28c18"/><circle cx="24.5" cy="18.5" r="1.9" fill="#f28c18"/></svg>',
 "yt": '<svg viewBox="0 0 32 32"><rect x="4" y="8" width="24" height="16" rx="5" fill="#fff"/><path d="M14 12.5v7l6-3.5z" fill="#ff1d3d"/></svg>',
 "tt": '<svg viewBox="0 0 32 32"><path d="M18 5h4c.4 3 2.3 5 5 5.3v4c-1.9 0-3.6-.6-5-1.6V20a7 7 0 1 1-7-7c.4 0 .7 0 1 .1v4.1a3 3 0 1 0 2 2.8z" fill="#fff"/></svg>',
 "ig": '<svg viewBox="0 0 32 32"><rect x="6" y="6" width="20" height="20" rx="6" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="16" cy="16" r="4.6" fill="none" stroke="#fff" stroke-width="2.6"/><circle cx="21.6" cy="10.4" r="1.6" fill="#fff"/></svg>',
 "fb": '<svg viewBox="0 0 32 32"><path d="M17.5 27V17h3.4l.5-4h-3.9v-2.5c0-1.2.4-2 2-2h2.1V5c-.4 0-1.6-.2-3-.2-3 0-5 1.8-5 5.1V13H10v4h3.6v10z" fill="#fff"/></svg>',
 "mail": '<svg viewBox="0 0 32 32"><rect x="5" y="8" width="22" height="16" rx="3.5" fill="#fff"/><path d="M6 10l10 7 10-7" fill="none" stroke="#7c5cc4" stroke-width="2.2"/></svg>',
}

GP = '<svg viewBox="0 0 512 512"><path d="M60 30L290 256 60 482c-10-6-16-17-16-31V61c0-14 6-25 16-31z" fill="#00c3ff"/><path d="M60 30c9-6 22-7 34-1l270 156-74 71z" fill="#00e077"/><path d="M60 482l230-226 74 71L94 483c-12 6-25 5-34-1z" fill="#ff3a44"/><path d="M364 185l70 40c24 14 24 48 0 62l-70 40-74-71z" fill="#ffd000"/></svg>'
PH = '<svg viewBox="0 0 32 32"><circle cx="16" cy="16" r="12" fill="none" stroke="#fff" stroke-width="2.2"/><ellipse cx="16" cy="16" rx="5.2" ry="12" fill="none" stroke="#fff" stroke-width="2"/><path d="M4.5 12h23M4.5 20h23" stroke="#fff" stroke-width="2"/></svg>'

def badges(STORE, playhref):
    return (f'<div class="bdg"><a href="{STORE}" aria-label="احصل عليه من Google Play">{GP}<span><small>احصل عليه من</small><b>Google Play</b></span></a>'
            f'<a href="{playhref}" aria-label="العب على الآيفون من المتصفح">{PH}<span><small>من المتصفح، العب على</small><b class="ar">الآيفون</b></span></a></div>')

def social_links(YT, IG, TT, FB):
    return [("game", "#f7931e", "العب على موقعنا", "ألعاب بدون تحميل", "play/"),
            ("yt", "#ff1d3d", "ألغاز توبس على يوتيوب", "فيديوهات ألغاز جديدة كل أسبوع", YT),
            ("tt", "#111", "تابعنا على تيك توك", "مقاطع قصيرة وألغاز سريعة", TT),
            ("mail", "#7c5cc4", "راسلنا", "Topsworld.dev@gmail.com", "mailto:Topsworld.dev@gmail.com")]

GAMES2 = [("cov_case", "ألغاز عيلتنا", "حرّك الأغراض واكبس الأزرار وحلّ ألغاز البيت", "app"),
          ("cov_cases", "قضايا عيلتنا", "مين الفاعل؟ اقرأ الأدلة واكشفه", "games/cases/"),
          ("cov_juice", "عصاير تيتا", "رتّب ألوان العصير بالقناني", "games/juice/"),
          ("cov_g1", "خمّن البلد", "أعلام وعواصم وخرائط من كل العالم", "app"),
          ("cov_quiz", "سؤال وجواب", "ديني، علوم، تاريخ… أربعة مستويات", "app"),
          ("cov_kitchen", "مطبخ العيلة", "وصفات بيتية مجرّبة بمقادير دقيقة", "recipes/"),
          ("cov_cards", "بطاقات بكلماتك", "اكتب جملتك وشاركها مع أحبابك", "games/cards/"),
          ("cov_kids", "ركن الصغار", "الوضوء والصلاة وجلسة مع جدّو", "app")]

def home(STORE, YT, IG, TT, FB, FAMILY, FAQ, recipes, rids=()):
    ql = "".join(f'<a class="card" href="{u}"><span class="ic" style="background:{c}">{ICON[k]}</span><span><b>{e(t)}</b><small>{e(s)}</small></span><span class="go">‹</span></a>'
                 for k, c, t, s, u in social_links(YT, IG, TT, FB) if u)
    gm = ""
    for img, t, d, link in GAMES2:
        web = link != "app"
        href = link if web else "app/"
        tag = "على الموقع" if link.startswith("games/") else ("وصفات" if link == "recipes/" else "بالتطبيق")
        gm += f'<a class="card gm" href="{href}"><img src="img/new/{img}.webp" alt="{e(t)}" loading="lazy"><div><span class="tg{"" if web else " app"}">{tag}</span><b>{e(t)}</b><small>{e(d)}</small></div></a>'
    st = "".join(f'<a class="card" href="stories/{s["id"]}.html"><img src="img/av/av_{s["who"]}.webp" alt="" loading="lazy"><span><b>{e(s["t"])}</b><small>{e(s["lesson"])}</small></span></a>' for s in STORIES)
    fam = "".join(f'<div class="card fm"><img src="img/av/av_{k}.webp" alt="{e(n)}" loading="lazy"><b>{e(n)}</b><small>{e(d)}</small></div>' for k, n, d in FAMILY)
    faq = "".join(f'<details class="card"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    data = json.dumps({"r": RIDDLES, "f": [t for _, t in FACTS]}, ensure_ascii=False).replace("</", "<\\/")
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
    return f"""<main class="h2">
<div id="spl" aria-hidden="true"><div class="lg"><img src="img/logo_tops.webp" alt=""><i></i><span class="sh"></span></div></div>
<script>try{{if(sessionStorage.getItem("spl"))document.getElementById("spl").remove();else sessionStorage.setItem("spl","1")}}catch(e){{}}
(function(){{var s=document.getElementById("spl");if(!s)return;var t0=Date.now();function go(){{setTimeout(function(){{s.classList.add("out");setTimeout(function(){{s.remove()}},500)}},Math.max(0,1900-(Date.now()-t0)))}}if(document.readyState==="complete")go();else addEventListener("load",go);setTimeout(function(){{s.classList.add("out")}},3500)}})();</script>
<section class="hx wrap">
 <img class="pic" src="img/new/hero_family.webp?v=3" alt="عيلة توبس" width="1100" height="543">
 <span class="pill">ألعاب ذكاء • قصص • معلومات</span>
 <h1>العب وفكّر مع عيلة توبس</h1>
 <p>ألغاز وألعاب وقصص ووصفات لكل العيلة، بالعربي ومجانًا.</p>
 {badges(STORE, "play/")}
 <div class="chips"><div><i style="background:#ffe1e6">🎁</i>مجاني بالكامل</div><div><i style="background:#e4f1ff">🗣️</i>بالعربي</div><div><i style="background:#e6f8ea">🔒</i>بدون حساب</div><div><i style="background:#efe7ff">👨‍👩‍👧</i>لكل العيلة</div></div>
</section>

<section class="wrap"><div class="hd"><div><h2>روابط سريعة</h2></div></div><div class="ql">{ql}</div></section>

<section class="wrap" id="games"><div class="hd"><div><h2>ألعابنا</h2><p class="sub">العب بعضها هنا مباشرة، والباقي بالتطبيق.</p></div></div>
<div class="scr">{gm}</div><p class="hint">اسحب لترى المزيد ←</p></section>

<section class="wrap" id="daily"><div class="hd"><div><h2>كل يوم شي جديد</h2><p class="sub">لغز تتحدّى فيه أهلك، ومعلومة تفاجئ فيها أصحابك.</p></div></div>
<div class="duo">
 <div class="card box r1"><img class="art" src="img/new/sec_riddle.webp" alt="" loading="lazy"><h3>لغز اليوم</h3><div class="q" id="rq"></div><div class="ans" id="ra"></div>
  <div class="row"><button class="b y" id="rs">شوف الحل</button><button class="b lt" id="rn">لغز تاني</button></div></div>
 <div class="card box r2"><img class="art" src="img/new/sec_facts.webp" alt="" loading="lazy"><h3>هل تعلم؟</h3><div class="q" id="fq"></div>
  <div class="row"><button class="b lt" id="fp">→ السابقة</button><button class="b dk" id="fn">التالية ←</button></div><span class="cnt" id="fc"></span></div>
</div></section>

{('<section class="wrap" id="pics"><div class="hd"><div><h2>ألغاز بالصور</h2><p class="sub">شوف الصورة وفكّر… وبعدين اكشف الحل.</p></div><a class="more" href="alghaz/">كل الألغاز ‹</a></div><div class="scr">' + "".join(f'<a class="card rd" href="alghaz/{r["id"]}.html"><img src="img/riddles/{r["img"]}" alt="{e(r["t"])}" loading="lazy"><div><span class="rc">{e(r["cat"])}</span><span class="rl l{r["lvl"]}">{LVL[r["lvl"]]}</span><b>{e(r["t"])}</b></div></a>' for r in rids[:8]) + '</div></section>') if rids else ''}

<section class="wrap" id="stories"><div class="hd"><div><h2>قصص توبس</h2><p class="sub">قصص قصيرة من بيت العيلة، وبآخر كل قصة عبرة.</p></div></div>
<div class="card lead"><img src="img/new/sec_stories.webp" alt="" loading="lazy"><p><b>جدّو بيحكي…</b>اقرأها مع أولادك قبل النوم، أو خلّيهم يقرؤوها لحالهم.</p></div>
<div class="st">{st}</div></section>

<section class="wrap"><div class="hd"><div><h2>من مطبخ العيلة</h2><p class="sub">وصفات بيتية مجرّبة بمقادير دقيقة.</p></div><a class="more" href="recipes/">كل الوصفات ‹</a></div>
<div class="scr">{recipes}</div></section>

<section class="wrap" id="family"><div class="hd"><div><h2>تعرّف على العيلة</h2><p class="sub">كل لغز فيه قصة مع واحد منهم.</p></div></div>
<div class="scr">{fam}</div></section>

<section class="wrap"><div class="hd"><div><h2>فيديوهاتنا</h2></div></div>
<div class="card vd"><img src="img/new/sec_videos.webp" alt="" loading="lazy"><div><b style="font-size:22px">ألغاز توبس على يوتيوب</b><p>مين الكذّاب؟ ألغاز البناية؟ تحدّيات للعيلة كلها، وفيديو جديد كل أسبوع.</p>
<div class="row"><a class="b dk" href="{YT}">▶ اشترك بالقناة</a></div></div></div></section>

<section class="wrap fq" id="faq"><div class="hd"><div><h2>أسئلة شائعة</h2></div></div>{faq}</section>

<section class="wrap"><div class="card fin"><h2>جاهز للتحدّي؟</h2><p class="sub">حمّل ألغاز توبس مجانًا، أو ابدأ اللعب الآن من المتصفح.</p>
{badges(STORE, "play/")}</div></section>
<script type="application/ld+json">{ld}</script>
<script>
{{const D={data};const $=i=>document.getElementById(i);
const day=Math.floor((Date.now()-new Date().getTimezoneOffset()*60000)/864e5);
let ri=day%D.r.length,fi=day%D.f.length;
function R(){{$("rq").textContent=D.r[ri][0];$("ra").textContent="الحل: "+D.r[ri][1];$("ra").classList.remove("on");$("rs").textContent="شوف الحل"}}
function F(){{$("fq").textContent=D.f[fi];$("fc").textContent=(fi+1)+" من "+D.f.length}}
$("rs").onclick=()=>{{const a=$("ra");a.classList.toggle("on");$("rs").textContent=a.classList.contains("on")?"خبّي الحل":"شوف الحل"}};
$("rn").onclick=()=>{{ri=(ri+1)%D.r.length;R()}};
$("fn").onclick=()=>{{fi=(fi+1)%D.f.length;F()}};$("fp").onclick=()=>{{fi=(fi-1+D.f.length)%D.f.length;F()}};
R();F();}}
</script>
</main>"""

def story_pages(page, STORE):
    for i, s in enumerate(STORIES):
        nxt = STORIES[(i + 1) % len(STORIES)]
        paras = "".join(f"<p>{e(p)}</p>" for p in s["body"])
        body = f"""<main class="h2"><div class="sp"><a class="back" href="../#stories">→ كل القصص</a>
<div class="card"><div class="who"><img src="../img/av/av_{s['who']}.webp" alt=""><h1>{e(s['t'])}</h1></div>
<article>{paras}</article><div class="moral"><span>العبرة</span>{e(s['lesson'])}</div></div>
<div class="card lead" style="margin-top:14px"><img src="../img/av/av_{nxt['who']}.webp" alt="" style="width:70px;border-radius:50%"><p><b>القصة التالية</b><a href="{nxt['id']}.html" style="color:inherit">{e(nxt['t'])} ‹</a></p></div>
<div class="card fin"><h2>عيلة توبس بتستناك!</h2><p class="sub">ألغاز وألعاب أكثر بالتطبيق، مجانًا.</p>{badges(STORE, "../play/")}</div>
</div></main>"""
        page(f"stories/{s['id']}.html", f"{s['t']} | قصص توبس", f"قصة قصيرة للأطفال من قصص عيلة توبس: {s['t']}. العبرة: {s['lesson']}", body, "../",
             None, f'<link rel="stylesheet" href="../home.css?v=12"><link rel="alternate" hreflang="en" href="https://topstobe.com/en/stories/{s["id"]}.html"><link rel="alternate" hreflang="de" href="https://topstobe.com/de/stories/{s["id"]}.html">')
    return [f"stories/{s['id']}.html" for s in STORIES]


# الألعاب على الموقع: كم مرحلة تجربة، وبعدها «حمّل التطبيق» (التطبيق نفسه وصفحة /play ما عليهم حد)
GATE = {"juice": ("function startLevel(L){", 5, ""), "cases": ("function start(L){", 4, "!WMODE&&")}  # قضية الأسبوع مفتوحة دائمًا

def gate_games(DOCS, STORE):
    import os
    for g, (fn, lim, cond) in GATE.items():
        f = os.path.join(DOCS, "games", g, "index.html")
        if not os.path.exists(f): continue
        s = open(f, encoding="utf-8").read()
        if "__gate" in s or fn not in s: continue
        s = s.replace(fn, fn + "if(" + cond + "window.__gate&&window.__gate(L))return;", 1)
        box = f"""<style>#gate{{position:fixed;inset:0;z-index:9999;display:none;place-items:center;background:rgba(10,16,45,.72);padding:18px;font-family:Baloo,system-ui,sans-serif}}#gate.on{{display:grid}}
#gate .gb{{background:#fff;border-radius:28px;max-width:380px;width:100%;padding:22px 20px 20px;text-align:center;color:#162048;box-shadow:0 20px 60px #0008;animation:gp .45s cubic-bezier(.2,.9,.3,1.3) both}}
@keyframes gp{{from{{opacity:0;transform:scale(.85)}}}}#gate img.t{{width:150px;margin:-60px auto 0;display:block}}#gate h3{{margin:6px 0 4px;font-size:25px}}#gate p{{margin:0 0 16px;color:#5d6890;font-weight:600;font-size:16px;line-height:1.6}}
#gate .gp{{direction:ltr;display:flex;align-items:center;justify-content:center;gap:8px;background:#000;color:#fff;border-radius:12px;height:54px;text-decoration:none;border:1px solid #a6a6a6}}#gate .gp svg{{width:26px;height:26px}}#gate .gp span{{display:flex;flex-direction:column;align-items:flex-start;line-height:1.1}}#gate .gp small{{font-size:11px}}#gate .gp b{{font:500 19px "Segoe UI",Roboto,Arial,sans-serif}}
#gate .lk{{display:block;margin-top:12px;color:#2F8CF0;font-weight:700;text-decoration:none;font-size:15px}}</style>
<div id="gate" role="dialog" aria-modal="true"><div class="gb"><img class="t" src="../../img/new/sec_riddle.webp" alt=""><h3>برافو! خلّصت مراحل التجربة 🎉</h3>
<p>كمّل باقي المراحل مجانًا بتطبيق ألغاز توبس، وفيه ألعاب وألغاز أكتر كمان.</p>
<a class="gp" href="{STORE}">{GP}<span><small>احصل عليه من</small><b>Google Play</b></span></a>
<a class="lk" href="../../play/">على الآيفون؟ كمّل من المتصفح ‹</a><a class="lk" href="../../" style="color:#5d6890">رجوع للموقع</a></div></div>
"""
        js = f'<script>window.__gate=function(L){{if(L<={lim})return false;var on=function(){{var g=document.getElementById("gate");if(g)g.classList.add("on")}};if(document.getElementById("gate"))on();else addEventListener("DOMContentLoaded",on);return true}};</script>'
        s = s.replace("<head>", "<head>" + js, 1) if "<head>" in s else js + s
        s = s.replace("</body>", box + "</body>", 1) if "</body>" in s else s + box
        open(f, "w", encoding="utf-8").write(s)


# ===== ألغاز بالصور: topstobe.com/alghaz/ =====
def riddles_available(ROOT):
    import os
    from riddles_img import RIDDLES
    return [r for r in RIDDLES if os.path.exists(os.path.join(ROOT, "site/riddles", r["img"]))]

LVL = {1: "سهل", 2: "متوسط", 3: "للعباقرة"}

def riddle_pages(page, STORE, ROOT, DOCS):
    import os, shutil
    rs = riddles_available(ROOT)
    os.makedirs(os.path.join(DOCS, "img/riddles"), exist_ok=True)
    for f in os.listdir(os.path.join(ROOT, "site/riddles")): shutil.copy(os.path.join(ROOT, "site/riddles", f), os.path.join(DOCS, "img/riddles", f))
    css = '<link rel="stylesheet" href="../home.css?v=12">'
    cards = "".join(f'<a class="card rd" href="{r["id"]}.html"><img src="../img/riddles/{r["img"]}" alt="{e(r["t"])}" loading="lazy"><div><span class="rc">{e(r["cat"])}</span><span class="rl l{r["lvl"]}">{LVL[r["lvl"]]}</span><b>{e(r["t"])}</b></div></a>' for r in rs)
    idx = f"""<main class="h2"><div class="wrap"><div class="hd"><div><h1 style="font-size:clamp(28px,5vw,40px);margin:26px 0 0;color:var(--n)">ألغاز بالصور</h1>
<p class="sub">شوف الصورة، فكّر منيح، وبعدين اكشف الحل. في ألغاز سهلة، وفي ألغاز للعباقرة بس!</p></div></div>
<div class="rgrid">{cards}</div>
<div class="card fin"><h2>بدك ألغاز أكتر؟</h2><p class="sub">مئات الألغاز بتطبيق ألغاز توبس، مجانًا.</p>{badges(STORE, "../play/")}</div></div></main>"""
    page("alghaz/index.html", "ألغاز بالصور مع الحل | ألغاز توبس", "ألغاز ذكاء بالصور مع الحل: ألغاز منطق ورياضيات وعلوم ومين الفاعل، من السهلة إلى ألغاز العباقرة.", idx, "../", None, css)
    urls = ["alghaz/"]
    for i, r in enumerate(rs):
        nx = rs[(i + 1) % len(rs)]; pv = rs[i - 1]
        body = f"""<main class="h2"><div class="sp rp2"><a class="back" href="./">→ كل الألغاز</a>
<div class="card"><div class="tags"><span class="rc">{e(r["cat"])}</span><span class="rl l{r["lvl"]}">{LVL[r["lvl"]]}</span></div>
<h1>{e(r["t"])}</h1><img class="rimg" src="../img/riddles/{r["img"]}" alt="{e(r["t"])}"><p class="rq">{e(r["q"])}</p>
<button class="b y" id="show" onclick="document.getElementById('ans').classList.add('on');this.remove()">اكشف الحل</button>
<div class="ansb" id="ans"><b>الحل: {e(r["a"])}</b><p>{e(r["e"])}</p></div></div>
<div class="rnav"><a class="card" href="{pv["id"]}.html">→ اللغز السابق</a><a class="card" href="{nx["id"]}.html">اللغز التالي ←</a></div>
<div class="card fin"><h2>حليته؟ 😎</h2><p class="sub">تحدّى حالك بمئات الألغاز بتطبيق ألغاز توبس.</p>{badges(STORE, "../play/")}</div>
</div></main>"""
        page(f"alghaz/{r['id']}.html", f"{r['t']} لغز بالصور مع الحل | ألغاز توبس", f"لغز {r['cat']}: {r['q'][:120]}", body, "../", None, css)
        urls.append(f"alghaz/{r['id']}.html")
    return urls, rs
