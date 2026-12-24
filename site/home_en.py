# English site: topstobe.com/en (home + stories), same look as the Arabic home
import os, json, html
import home_new
import content_en, content_de
C = {"en": content_en, "de": content_de}
T = {
 "en": dict(get="GET IT ON", web="PLAY IN YOUR BROWSER", webb="on iPhone", brand="Tops Quiz",
   nav=["Games", "Riddle of the day", "Stories", "Family", "FAQ"], fdesc="Riddles, games, stories and recipes for the whole family. Free.",
   fnav=["Games", "Stories", "Riddle of the day", "The app", "Privacy"],
   ql=[("Play on our website", "No download needed"), ("Tops Quiz on YouTube", "New riddle videos every week"), ("Follow us on TikTok", "Short clips and quick riddles"), ("Contact us", "Topsworld.dev@gmail.com")],
   games=[("Family Riddles", "Move things, press buttons and solve puzzles around the house"), ("Family Cases", "Who did it? Read the clues and find out"), ("Teta's Juices", "Sort the juice colours into the bottles"), ("Guess the Country", "Flags, capitals and maps from all over the world"), ("Quiz Time", "Faith, science, history… four levels"), ("Family Kitchen", "Tried and tested home recipes"), ("Your Words Cards", "Write your words and share a pretty card"), ("Little Ones' Corner", "Learning wudu and prayer with Jiddo")],
   tags=("Play online", "Recipes", "In the app"),
   pill="Brain games • Stories • Fun facts", h1="Play and think with the Tops family", lead="Riddles, games, stories and recipes for the whole family. Free.",
   note="The app now speaks English, German and Arabic!",
   chips=["Totally free", "Brain games", "No account", "For all the family"], hql="Quick links",
   hg="Our games", sg="Play some of them right here, and the rest in the app, now in English.", swipe="Swipe for more →",
   hd="Something new every day", sd="A riddle to test your family, and a fact to surprise your friends.",
   rd="Riddle of the day", show="Show answer", hide="Hide answer", another="Another riddle", ans="Answer: ", dyk="Did you know?", prev="← Previous", nxt="Next →", of=" of ",
   hs="Tops stories", ss="Short stories from the family home, each with a lesson at the end.", lead2b="Story time with Jiddo…", lead2="Read them with your children at bedtime, or let them read on their own.",
   hf="Meet the family", sf="Every riddle has a story with one of them.",
   hv="Our videos", vt="Tops Quiz on YouTube", vp="Who's the liar? Building riddles? Family challenges, with a new video every week (in Arabic).", sub="▶ Subscribe",
   hq="Questions", fin="Ready for the challenge?", fins="Get Tops Quiz for free, or start playing in your browser now.",
   title="Tops Quiz: brain games, riddles and stories for the whole family",
   desc="Tops Quiz: free family brain games, a riddle of the day, fun facts and short stories with a lesson. Play in your browser or get the app on Google Play.",
   allst="← All stories", lesson="The lesson", nexts="Next story", wait="The Tops family is waiting for you!", waits="More riddles and games in the app, for free.",
   soon_t="Coming soon in English!", soon_p="This web version is in Arabic. The Tops Quiz app is already in English!", soon_go="Play in Arabic anyway", soon_ok="OK, I'll wait",
   stt="Tops stories", stdesc="A short story for children from the Tops family: {t}. The lesson: {l}", family_alt="The Tops family"),
 "de": dict(get="JETZT BEI", web="IM BROWSER SPIELEN", webb="auf dem iPhone", brand="Tops Quiz",
   nav=["Spiele", "Rätsel des Tages", "Geschichten", "Familie", "Fragen"], fdesc="Rätsel, Spiele, Geschichten und Rezepte für die ganze Familie. Kostenlos.",
   fnav=["Spiele", "Geschichten", "Rätsel des Tages", "Die App", "Datenschutz"],
   ql=[("Auf unserer Website spielen", "Ganz ohne Download"), ("Tops Quiz auf YouTube", "Jede Woche neue Rätselvideos"), ("Folge uns auf TikTok", "Kurze Clips und schnelle Rätsel"), ("Schreib uns", "Topsworld.dev@gmail.com")],
   games=[("Familienrätsel", "Dinge verschieben, Knöpfe drücken und Rätsel im ganzen Haus lösen"), ("Familienfälle", "Wer war es? Lies die Hinweise und finde es heraus"), ("Tetas Säfte", "Sortiere die Saftfarben in die Flaschen"), ("Rate das Land", "Flaggen, Hauptstädte und Karten aus aller Welt"), ("Quiz-Zeit", "Glaube, Wissenschaft, Geschichte… vier Stufen"), ("Familienküche", "Erprobte Rezepte von zu Hause"), ("Deine Wortkarten", "Schreib deine Worte und teile eine schöne Karte"), ("Kinderecke", "Wudu und Gebet lernen mit Jiddo")],
   tags=("Online spielen", "Rezepte", "In der App"),
   pill="Denkspiele • Geschichten • Fakten", h1="Spielen und denken mit der Familie Tops", lead="Rätsel, Spiele, Geschichten und Rezepte für die ganze Familie. Kostenlos.",
   note="Die App gibt es jetzt auf Deutsch, Englisch und Arabisch!",
   chips=["Ganz kostenlos", "Denkspiele", "Kein Konto", "Für die ganze Familie"], hql="Schnelle Links",
   hg="Unsere Spiele", sg="Einige kannst du direkt hier spielen, den Rest in der App, jetzt auch auf Deutsch.", swipe="Wischen für mehr →",
   hd="Jeden Tag etwas Neues", sd="Ein Rätsel für deine Familie und ein Fakt, der deine Freunde überrascht.",
   rd="Rätsel des Tages", show="Lösung zeigen", hide="Lösung verstecken", another="Neues Rätsel", ans="Lösung: ", dyk="Wusstest du?", prev="← Zurück", nxt="Weiter →", of=" von ",
   hs="Tops Geschichten", ss="Kurze Geschichten aus dem Familienhaus, jede mit einer Lehre am Ende.", lead2b="Geschichtenzeit mit Jiddo…", lead2="Lies sie deinen Kindern vor dem Schlafen vor, oder lass sie selbst lesen.",
   hf="Lerne die Familie kennen", sf="Hinter jedem Rätsel steckt eine Geschichte mit einem von ihnen.",
   hv="Unsere Videos", vt="Tops Quiz auf YouTube", vp="Wer ist der Lügner? Rätsel im Hochhaus? Familien-Challenges, jede Woche ein neues Video (auf Arabisch).", sub="▶ Abonnieren",
   hq="Fragen", fin="Bereit für die Herausforderung?", fins="Hol dir Tops Quiz kostenlos, oder spiel jetzt direkt im Browser.",
   title="Tops Quiz: Denkspiele, Rätsel und Geschichten für die ganze Familie",
   desc="Tops Quiz: kostenlose Denkspiele für die Familie, ein Rätsel des Tages, spannende Fakten und kurze Geschichten mit einer Lehre. Im Browser spielen oder die App bei Google Play holen.",
   allst="← Alle Geschichten", lesson="Die Lehre", nexts="Nächste Geschichte", wait="Die Familie Tops wartet auf dich!", waits="Mehr Rätsel und Spiele in der App, kostenlos.",
   soon_t="Bald auch auf Deutsch!", soon_p="Diese Web-Version ist auf Arabisch. Die App Tops Quiz gibt es schon auf Deutsch!", soon_go="Trotzdem auf Arabisch spielen", soon_ok="OK, ich warte",
   stt="Tops Geschichten", stdesc="Eine kurze Kindergeschichte von der Familie Tops: {t}. Die Lehre: {l}", family_alt="Die Familie Tops"),
}
LN = {"ar": ("العربية", ""), "en": ("English", "en/"), "de": ("Deutsch", "de/")}

def e(x): return html.escape(str(x), quote=True)
I = home_new.ICON

def badges(L, STORE, playhref):
    t = T[L]
    return (f'<div class="bdg"><a href="{STORE}" aria-label="Google Play">{home_new.GP}<span><small>{t["get"]}</small><b>Google Play</b></span></a>'
            f'<a href="{playhref}" aria-label="{e(t["web"])}">{home_new.PH}<span><small>{t["web"]}</small><b>{t["webb"]}</b></span></a></div>')

GLOBE = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><ellipse cx="12" cy="12" rx="4" ry="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.5 9h17M3.5 15h17" stroke="currentColor" stroke-width="1.8"/></svg>'
def langs(L, root, path):
    # قائمة لغات بتنزل لتحت: root من الصفحة لجذر الموقع، path نفس الصفحة باللغات التانية
    items = "".join(f'<a href="{root}{LN[k][1]}{path}" lang="{k}"{" class=on" if k == L else ""}>{LN[k][0]}{" ✓" if k == L else ""}</a>' for k in ("ar", "en", "de"))
    return f'<details class="lsel"><summary>{GLOBE}<span>{LN[L][0]}</span><i>▾</i></summary><div>{items}</div></details>'

def head(L, SITE, path, title, desc, up):
    t = T[L]; url = SITE + L + "/" + path.replace("index.html", "")
    alts = "".join(f'<link rel="alternate" hreflang="{k}" href="{SITE}{LN[k][1]}{path.replace("index.html", "")}">' for k in ("ar", "en", "de"))
    return f"""<!DOCTYPE html><html lang="{L}" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">{alts}<link rel="alternate" hreflang="x-default" href="{SITE}{path.replace("index.html", "")}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}img/og.jpg"><meta property="og:type" content="website"><meta name="theme-color" content="#2F8CF0">
<link rel="icon" href="{up}img/icon.png"><link rel="stylesheet" href="{up}site.css?v=8"><link rel="stylesheet" href="{up}home.css?v=12"></head><body>
<header class="top"><a href="{up}{L}/" class="brand"><img src="{up}img/logo_tops.webp" alt="{t['brand']}"></a>
<nav>{"".join(f'<a href="{up}{L}/#{h}">{n}</a>' for h, n in zip(["games", "daily", "stories", "family", "faq"], t["nav"]))}<a href="{up}{L}/alghaz/">{__import__("riddles_intl").UI[L]["nav"]}</a></nav>
{langs(L, up, path.replace("index.html", ""))}</header>
"""

def foot(L, up, YT, IG, TT, FB):
    t = T[L]
    return f"""<footer class="ft"><div class="ftw"><a href="{up}{L}/" class="ftl"><img src="{up}img/logo_tops.webp" alt="{t['brand']}"></a>
<p class="ftd">{t['fdesc']}</p>
<div class="fts"><a href="{YT}" aria-label="YouTube" style="background:#ff1d3d">{I["yt"]}</a><a href="{TT}" aria-label="TikTok" style="background:#111">{I["tt"]}</a><a href="{IG}" aria-label="Instagram" style="background:linear-gradient(45deg,#f9a825,#e1306c 55%,#833ab4)">{I["ig"]}</a><a href="{FB}" aria-label="Facebook" style="background:#1877f2">{I["fb"]}</a></div>
<nav class="ftn">{"".join(f'<a href="{u}">{n}</a>' for u, n in zip([f"{up}{L}/#games", f"{up}{L}/#stories", f"{up}{L}/#daily", f"{up}app/", f"{up}privacy.html"], t["fnav"]))}{"".join(f'<a href="{up}{LN[k][1]}" lang="{k}">{LN[k][0]}</a>' for k in ("ar", "en", "de") if k != L)}</nav>
<p class="ftc">© 2026 {t['brand']} • Topstobe</p></div></footer>
<div id="soon" role="dialog" aria-modal="true"><div class="sb"><img src="{up}img/new/sec_riddle.webp" alt=""><h3>{t['soon_t']}</h3><p>{t['soon_p']}</p>
<button class="b dk" id="soonOk">{t['soon_ok']}</button><a id="soonGo" href="#">{t['soon_go']} ›</a></div></div>
<script>{{const m=document.getElementById("soon"),go=document.getElementById("soonGo");
const LG=document.documentElement.lang.slice(0,2),GP="https://play.google.com/store/apps/details?id=com.niotron.art7modern.tops&hl="+LG; /* التطبيق صار مترجم: رسالة «قريبًا» بس لألعاب الموقع العربية */
document.querySelectorAll("a[href]").forEach(a=>{{const h=a.getAttribute("href");if(/play[/]$/.test(h))a.href=h+"?lang="+LG;else if(/app[/]$/.test(h)||/play[.]google[.]com/.test(h))a.href=GP;if(/games[/]/.test(h)&&!a.closest("#soon"))a.addEventListener("click",ev=>{{ev.preventDefault();go.href=h;m.classList.add("on")}})}});
document.getElementById("soonOk").onclick=()=>m.classList.remove("on");m.addEventListener("click",ev=>{{if(ev.target===m)m.classList.remove("on")}});}}</script>
</body></html>"""

LINKS = [("game", "#f7931e", "play/"), ("yt", "#ff1d3d", "YT"), ("tt", "#111", "TT"), ("mail", "#7c5cc4", "mailto:Topsworld.dev@gmail.com")]
GAMES = [("cov_case", "app"), ("cov_cases", "games/cases/"), ("cov_juice", "games/juice/"), ("cov_g1", "app"), ("cov_quiz", "app"), ("cov_kitchen", "recipes/"), ("cov_cards", "games/cards/"), ("cov_kids", "app")]

def build(DOCS, SITE, STORE, YT, IG, TT, FB):
    urls = []
    for L in ("en", "de"):
        urls += build_lang(L, DOCS, SITE, STORE, YT, IG, TT, FB)
    return urls

def build_lang(L, DOCS, SITE, STORE, YT, IG, TT, FB):
    t, c, up = T[L], C[L], "../"
    r_urls, r_sec = riddle_pages_lang(L, DOCS, SITE, STORE, YT, IG, TT, FB)
    real = {"YT": YT, "TT": TT}
    ql = "".join(f'<a class="card" href="{up + u if u == "play/" else real.get(u, u)}"><span class="ic" style="background:{col}">{I[k]}</span><span><b>{e(a)}</b><small>{e(b)}</small></span><span class="go">›</span></a>'
                 for (k, col, u), (a, b) in zip(LINKS, t["ql"]))
    gm = ""
    for (img, link), (nm, d) in zip(GAMES, t["games"]):
        web = link != "app"
        tag = t["tags"][0] if link.startswith("games/") else (t["tags"][1] if link == "recipes/" else t["tags"][2])
        gm += f'<a class="card gm" href="{up + link if web else up + "app/"}"><img src="{up}img/new/{img}.webp" alt="{e(nm)}" loading="lazy"><div><span class="tg{"" if web else " app"}">{tag}</span><b>{e(nm)}</b><small>{e(d)}</small></div></a>'
    st = "".join(f'<a class="card" href="stories/{s["id"]}.html"><img src="{up}img/av/av_{s["who"]}.webp" alt="" loading="lazy"><span><b>{e(s["t"])}</b><small>{e(s["lesson"])}</small></span></a>' for s in c.STORIES)
    fam = "".join(f'<div class="card fm"><img src="{up}img/av/av_{k}.webp" alt="{e(n)}" loading="lazy"><b>{e(n)}</b><small>{e(d)}</small></div>' for k, n, d in c.FAMILY)
    faq = "".join(f'<details class="card"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c.FAQ)
    data = json.dumps({"r": c.RIDDLES, "f": c.FACTS, "t": {k: t[k] for k in ("show", "hide", "ans", "of")}}, ensure_ascii=False).replace("</", "<\\/")
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c.FAQ]}, ensure_ascii=False)
    chips = "".join(f'<div><i style="background:{bg}">{em}</i>{e(x)}</div>' for (bg, em), x in zip([("#ffe1e6", "🎁"), ("#e4f1ff", "🧠"), ("#e6f8ea", "🔒"), ("#efe7ff", "👨‍👩‍👧")], t["chips"]))
    body = f"""<main class="h2">
<div id="spl" aria-hidden="true"><div class="lg"><img src="{up}img/logo_tops.webp" alt=""><i></i><span class="sh"></span></div></div>
<script>try{{if(sessionStorage.getItem("spl"))document.getElementById("spl").remove();else sessionStorage.setItem("spl","1")}}catch(e){{}}
(function(){{var s=document.getElementById("spl");if(!s)return;var t0=Date.now();function go(){{setTimeout(function(){{s.classList.add("out");setTimeout(function(){{s.remove()}},500)}},Math.max(0,1900-(Date.now()-t0)))}}if(document.readyState==="complete")go();else addEventListener("load",go);setTimeout(function(){{s.classList.add("out")}},3500)}})();</script>
<section class="hx wrap">
 <img class="pic" src="{up}img/new/hero_family.webp?v=3" alt="{e(t['family_alt'])}" width="1100" height="543">
 <span class="pill">{t['pill']}</span>
 <h1>{t['h1']}</h1>
 <p>{t['lead']}</p>
 {badges(L, STORE, up + "play/")}
 <p class="lnote">{t['note']}</p>
 <div class="chips">{chips}</div>
</section>

<section class="wrap"><div class="hd"><div><h2>{t['hql']}</h2></div></div><div class="ql">{ql}</div></section>

<section class="wrap" id="games"><div class="hd"><div><h2>{t['hg']}</h2><p class="sub">{t['sg']}</p></div></div>
<div class="scr">{gm}</div><p class="hint">{t['swipe']}</p></section>

<section class="wrap" id="daily"><div class="hd"><div><h2>{t['hd']}</h2><p class="sub">{t['sd']}</p></div></div>
<div class="duo">
 <div class="card box r1"><img class="art" src="{up}img/new/sec_riddle.webp" alt="" loading="lazy"><h3>{t['rd']}</h3><div class="q" id="rq"></div><div class="ans" id="ra"></div>
  <div class="row"><button class="b y" id="rs">{t['show']}</button><button class="b lt" id="rn">{t['another']}</button></div></div>
 <div class="card box r2"><img class="art" src="{up}img/new/sec_facts.webp" alt="" loading="lazy"><h3>{t['dyk']}</h3><div class="q" id="fq"></div>
  <div class="row"><button class="b lt" id="fp">{t['prev']}</button><button class="b dk" id="fn">{t['nxt']}</button></div><span class="cnt" id="fc"></span></div>
</div></section>

{r_sec}

<section class="wrap" id="stories"><div class="hd"><div><h2>{t['hs']}</h2><p class="sub">{t['ss']}</p></div></div>
<div class="card lead"><img src="{up}img/new/sec_stories.webp" alt="" loading="lazy"><p><b>{t['lead2b']}</b>{t['lead2']}</p></div>
<div class="st">{st}</div></section>

<section class="wrap" id="family"><div class="hd"><div><h2>{t['hf']}</h2><p class="sub">{t['sf']}</p></div></div>
<div class="scr">{fam}</div></section>

<section class="wrap"><div class="hd"><div><h2>{t['hv']}</h2></div></div>
<div class="card vd"><img src="{up}img/new/sec_videos.webp" alt="" loading="lazy"><div><b style="font-size:22px">{t['vt']}</b><p>{t['vp']}</p>
<div class="row"><a class="b dk" href="{YT}">{t['sub']}</a></div></div></div></section>

<section class="wrap fq" id="faq"><div class="hd"><div><h2>{t['hq']}</h2></div></div>{faq}</section>

<section class="wrap"><div class="card fin"><h2>{t['fin']}</h2><p class="sub">{t['fins']}</p>
{badges(L, STORE, up + "play/")}</div></section>
<script type="application/ld+json">{ld}</script>
<script>
{{const D={data};const $=i=>document.getElementById(i);
const day=Math.floor((Date.now()-new Date().getTimezoneOffset()*60000)/864e5);
let ri=day%D.r.length,fi=day%D.f.length;
function R(){{$("rq").textContent=D.r[ri][0];$("ra").textContent=D.t.ans+D.r[ri][1];$("ra").classList.remove("on");$("rs").textContent=D.t.show}}
function F(){{$("fq").textContent=D.f[fi];$("fc").textContent=(fi+1)+D.t.of+D.f.length}}
$("rs").onclick=()=>{{const a=$("ra");a.classList.toggle("on");$("rs").textContent=a.classList.contains("on")?D.t.hide:D.t.show}};
$("rn").onclick=()=>{{ri=(ri+1)%D.r.length;R()}};
$("fn").onclick=()=>{{fi=(fi+1)%D.f.length;F()}};$("fp").onclick=()=>{{fi=(fi-1+D.f.length)%D.f.length;F()}};
R();F();}}
</script>
</main>"""
    os.makedirs(os.path.join(DOCS, L, "stories"), exist_ok=True)
    out = head(L, SITE, "index.html", t["title"], t["desc"], up) + body + foot(L, up, YT, IG, TT, FB)
    open(os.path.join(DOCS, L, "index.html"), "w", encoding="utf-8").write(out)
    urls = [f"{L}/"] + r_urls
    up2 = "../../"
    for i, s in enumerate(c.STORIES):
        nxt = c.STORIES[(i + 1) % len(c.STORIES)]
        paras = "".join(f"<p>{e(p)}</p>" for p in s["body"])
        b = f"""<main class="h2"><div class="sp"><a class="back" href="../#stories">{t['allst']}</a>
<div class="card"><div class="who"><img src="{up2}img/av/av_{s['who']}.webp" alt=""><h1>{e(s['t'])}</h1></div>
<article>{paras}</article><div class="moral"><span>{t['lesson']}</span>{e(s['lesson'])}</div></div>
<div class="card lead" style="margin-top:14px"><img src="{up2}img/av/av_{nxt['who']}.webp" alt="" style="width:70px;border-radius:50%"><p><b>{t['nexts']}</b><a href="{nxt['id']}.html" style="color:inherit">{e(nxt['t'])} ›</a></p></div>
<div class="card fin"><h2>{t['wait']}</h2><p class="sub">{t['waits']}</p>{badges(L, STORE, up2 + "play/")}</div>
</div></main>"""
        path = f"stories/{s['id']}.html"
        pg = head(L, SITE, path, f"{s['t']} | {t['stt']}", t["stdesc"].format(t=s["t"], l=s["lesson"]), up2)
        open(os.path.join(DOCS, L, "stories", f"{s['id']}.html"), "w", encoding="utf-8").write(pg + b + foot(L, up2, YT, IG, TT, FB))
        urls.append(f"{L}/{path}")
    return urls


# ===== Bilderrätsel / Picture riddles: /en/alghaz/ و /de/alghaz/ =====
def riddle_pages_lang(L, DOCS, SITE, STORE, YT, IG, TT, FB):
    import riddles_intl as RI
    from riddles_img import RIDDLES
    u = RI.UI[L]; up = "../../"
    rs = [dict(r, **RI.R[r["id"]][L]) for r in RIDDLES if r["id"] in RI.R and os.path.exists(os.path.join(DOCS, "img/riddles", r["img"]))]
    def img(r): return (r["img"].replace(".webp", f"-{L}.webp") if r["id"] in RI.IMG_LANG else r["img"])
    def tags(r): return f'<span class="rc">{e(r["cat"])}</span><span class="rl l{r["lvl"]}">{RI.LVL[L][r["lvl"]]}</span>'
    os.makedirs(os.path.join(DOCS, L, "alghaz"), exist_ok=True)
    cards = "".join(f'<a class="card rd" href="{r["id"]}.html"><img src="{up}img/riddles/{img(r)}" alt="{e(r["t"])}" loading="lazy"><div>{tags(r)}<b>{e(r["t"])}</b></div></a>' for r in rs)
    idx = f"""<main class="h2"><div class="wrap"><div class="hd"><div><h1 style="font-size:clamp(28px,5vw,40px);margin:26px 0 0;color:var(--n)">{u['h']}</h1><p class="sub">{u['sub']}</p></div></div>
<div class="rgrid">{cards}</div><div class="card fin"><h2>{u['more']}</h2><p class="sub">{u['mores']}</p>{badges(L, STORE, up + "play/")}</div></div></main>"""
    open(os.path.join(DOCS, L, "alghaz", "index.html"), "w", encoding="utf-8").write(head(L, SITE, "alghaz/index.html", u["title"], u["desc"], up) + idx + foot(L, up, YT, IG, TT, FB))
    urls = [f"{L}/alghaz/"]
    for i, r in enumerate(rs):
        nx = rs[(i + 1) % len(rs)]; pv = rs[i - 1]
        b = f"""<main class="h2"><div class="sp rp2"><a class="back" href="./">{u['back']}</a>
<div class="card"><div class="tags">{tags(r)}</div><h1>{e(r["t"])}</h1><img class="rimg" src="{up}img/riddles/{img(r)}" alt="{e(r["t"])}"><p class="rq">{e(r["q"])}</p>
<button class="b y" id="show" onclick="document.getElementById('ans').classList.add('on');this.remove()">{u['show']}</button>
<div class="ansb" id="ans"><b>{u['ans']}{e(r["a"])}</b><p>{e(r["e"])}</p></div></div>
<div class="rnav"><a class="card" href="{pv["id"]}.html">{u['prev']}</a><a class="card" href="{nx["id"]}.html">{u['next']}</a></div>
<div class="card fin"><h2>{u['solved']}</h2><p class="sub">{u['solveds']}</p>{badges(L, STORE, up + "play/")}</div></div></main>"""
        open(os.path.join(DOCS, L, "alghaz", f"{r['id']}.html"), "w", encoding="utf-8").write(head(L, SITE, f"alghaz/{r['id']}.html", f"{r['t']} | {u['h']} | Tops Quiz", r["q"][:150], up) + b + foot(L, up, YT, IG, TT, FB))
        urls.append(f"{L}/alghaz/{r['id']}.html")
    home_sec = (f'<section class="wrap" id="pics"><div class="hd"><div><h2>{u["h"]}</h2><p class="sub">{u["homesub"]}</p></div><a class="more" href="alghaz/">{u["all"]} ›</a></div><div class="scr">'
                + "".join(f'<a class="card rd" href="alghaz/{r["id"]}.html"><img src="../img/riddles/{img(r)}" alt="{e(r["t"])}" loading="lazy"><div>{tags(r)}<b>{e(r["t"])}</b></div></a>' for r in rs[:8]) + '</div></section>') if rs else ""
    return urls, home_sec
