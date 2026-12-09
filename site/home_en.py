# English site: topstobe.com/en (home + stories), same look as the Arabic home
import os, json, html
import home_new
from content_en import RIDDLES, FACTS, FAMILY, FAQ, STORIES

def e(x): return html.escape(str(x), quote=True)
I = home_new.ICON

def badges(STORE, playhref):
    return (f'<div class="bdg"><a href="{STORE}" aria-label="Get it on Google Play">{home_new.GP}<span><small>GET IT ON</small><b>Google Play</b></span></a>'
            f'<a href="{playhref}" aria-label="Play in your browser on iPhone">{home_new.PH}<span><small>PLAY IN YOUR BROWSER</small><b>on iPhone</b></span></a></div>')

def head(SITE, path, title, desc, root, ar_path):
    url = SITE + "en/" + path.replace("index.html", "")
    return f"""<!DOCTYPE html><html lang="en" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{url}"><link rel="alternate" hreflang="ar" href="{SITE}{ar_path}"><link rel="alternate" hreflang="x-default" href="{SITE}{ar_path}">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:image" content="{SITE}img/og.jpg"><meta property="og:type" content="website"><meta name="theme-color" content="#2F8CF0">
<link rel="icon" href="{root}../img/icon.png"><link rel="stylesheet" href="{root}../site.css"><link rel="stylesheet" href="{root}../home.css?v=5"></head><body>
<header class="top"><a href="{root}" class="brand"><img src="{root}../img/logo.webp" alt="Tops Puzzles"></a>
<nav><a href="{root}#games">Games</a><a href="{root}#daily">Riddle of the day</a><a href="{root}#stories">Stories</a><a href="{root}#family">Family</a><a href="{root}#faq">FAQ</a></nav>
<a href="{root}../{ar_path}" class="lng" lang="ar">العربية</a><a href="{{STORE}}" class="pl">▶ Get the app</a></header>
"""

def foot(root, YT, IG, TT, FB):
    return f"""<footer class="ft"><div class="ftw"><a href="{root}" class="ftl"><img src="{root}../img/logo.webp" alt="Tops Puzzles"></a>
<p class="ftd">Riddles, games, stories and recipes for the whole family. Free.</p>
<div class="fts"><a href="{YT}" aria-label="YouTube" style="background:#ff1d3d">{I["yt"]}</a><a href="{TT}" aria-label="TikTok" style="background:#111">{I["tt"]}</a><a href="{IG}" aria-label="Instagram" style="background:linear-gradient(45deg,#f9a825,#e1306c 55%,#833ab4)">{I["ig"]}</a><a href="{FB}" aria-label="Facebook" style="background:#1877f2">{I["fb"]}</a></div>
<nav class="ftn"><a href="{root}#games">Games</a><a href="{root}#stories">Stories</a><a href="{root}#daily">Riddle of the day</a><a href="{root}../app/">The app</a><a href="{root}../privacy.html">Privacy</a><a href="{root}../" lang="ar">العربية</a></nav>
<p class="ftm">Topsworld.dev@gmail.com</p>
<p class="ftc">© 2026 Tops Puzzles • Topstobe</p></div></footer></body></html>"""

GAMES = [("cov_case", "Family Riddles", "Move things, press buttons and solve puzzles around the house", "app"),
         ("cov_cases", "Family Cases", "Who did it? Read the clues and find out", "games/cases/"),
         ("cov_juice", "Teta's Juices", "Sort the juice colours into the bottles", "games/juice/"),
         ("cov_g1", "Guess the Country", "Flags, capitals and maps from all over the world", "app"),
         ("cov_quiz", "Quiz Time", "Faith, science, history… four levels", "app"),
         ("cov_kitchen", "Family Kitchen", "Tried and tested home recipes", "recipes/"),
         ("cov_cards", "Your Words Cards", "Write your words and share a pretty card", "games/cards/"),
         ("cov_kids", "Little Ones' Corner", "Learning wudu and prayer with Jiddo", "app")]

def build(DOCS, SITE, STORE, YT, IG, TT, FB):
    links = [("game", "#f7931e", "Play on our website", "No download needed", "../play/"),
             ("yt", "#ff1d3d", "Tops Puzzles on YouTube", "New riddle videos every week", YT),
             ("tt", "#111", "Follow us on TikTok", "Short clips and quick riddles", TT),
             ("ig", "linear-gradient(45deg,#f9a825,#e1306c 55%,#833ab4)", "Follow us on Instagram", "Riddles and shorts every day", IG),
             ("fb", "#1877f2", "Our Facebook page", "News and new riddles", FB),
             ("mail", "#7c5cc4", "Contact us", "Topsworld.dev@gmail.com", "mailto:Topsworld.dev@gmail.com")]
    ql = "".join(f'<a class="card" href="{u}"><span class="ic" style="background:{c}">{I[k]}</span><span><b>{e(t)}</b><small>{e(s)}</small></span><span class="go">›</span></a>' for k, c, t, s, u in links)
    gm = ""
    for img, t, d, link in GAMES:
        web = link != "app"
        tag = "Play online" if link.startswith("games/") else ("Recipes" if link == "recipes/" else "In the app")
        gm += f'<a class="card gm" href="{"../" + link if web else "../app/"}"><img src="../img/new/{img}.webp" alt="{e(t)}" loading="lazy"><div><span class="tg{"" if web else " app"}">{tag}</span><b>{e(t)}</b><small>{e(d)}</small></div></a>'
    st = "".join(f'<a class="card" href="stories/{s["id"]}.html"><img src="../img/av/av_{s["who"]}.webp" alt="" loading="lazy"><span><b>{e(s["t"])}</b><small>{e(s["lesson"])}</small></span></a>' for s in STORIES)
    fam = "".join(f'<div class="card fm"><img src="../img/av/av_{k}.webp" alt="{e(n)}" loading="lazy"><b>{e(n)}</b><small>{e(d)}</small></div>' for k, n, d in FAMILY)
    faq = "".join(f'<details class="card"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    data = json.dumps({"r": RIDDLES, "f": FACTS}, ensure_ascii=False).replace("</", "<\\/")
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
    body = f"""<main class="h2">
<div id="spl" aria-hidden="true"><div class="lg"><img src="../img/logo.webp" alt=""><i></i><span class="sh"></span></div></div>
<script>try{{if(sessionStorage.getItem("spl"))document.getElementById("spl").remove();else sessionStorage.setItem("spl","1")}}catch(e){{}}
(function(){{var s=document.getElementById("spl");if(!s)return;var t0=Date.now();function go(){{setTimeout(function(){{s.classList.add("out");setTimeout(function(){{s.remove()}},500)}},Math.max(0,1900-(Date.now()-t0)))}}if(document.readyState==="complete")go();else addEventListener("load",go);setTimeout(function(){{s.classList.add("out")}},3500)}})();</script>
<section class="hx wrap">
 <img class="pic" src="../img/new/hero_family.webp?v=3" alt="The Tops family" width="1100" height="543">
 <span class="pill">Brain games • Stories • Fun facts</span>
 <h1>Play and think with the Tops family</h1>
 <p>Riddles, games, stories and recipes for the whole family. Free.</p>
 {badges(STORE, "../play/")}
 <p class="lnote">The app and games are in Arabic for now. English is on the way!</p>
 <div class="chips"><div><i style="background:#ffe1e6">🎁</i>Totally free</div><div><i style="background:#e4f1ff">🧠</i>Brain games</div><div><i style="background:#e6f8ea">🔒</i>No account</div><div><i style="background:#efe7ff">👨‍👩‍👧</i>For all the family</div></div>
</section>

<section class="wrap"><div class="hd"><div><h2>Quick links</h2></div></div><div class="ql">{ql}</div></section>

<section class="wrap" id="games"><div class="hd"><div><h2>Our games</h2><p class="sub">Play some of them right here, and the rest in the app (in Arabic for now).</p></div></div>
<div class="scr">{gm}</div><p class="hint">Swipe for more →</p></section>

<section class="wrap" id="daily"><div class="hd"><div><h2>Something new every day</h2><p class="sub">A riddle to test your family, and a fact to surprise your friends.</p></div></div>
<div class="duo">
 <div class="card box r1"><img class="art" src="../img/new/sec_riddle.webp" alt="" loading="lazy"><h3>Riddle of the day</h3><div class="q" id="rq"></div><div class="ans" id="ra"></div>
  <div class="row"><button class="b y" id="rs">Show answer</button><button class="b lt" id="rn">Another riddle</button></div></div>
 <div class="card box r2"><img class="art" src="../img/new/sec_facts.webp" alt="" loading="lazy"><h3>Did you know?</h3><div class="q" id="fq"></div>
  <div class="row"><button class="b lt" id="fp">← Previous</button><button class="b dk" id="fn">Next →</button></div><span class="cnt" id="fc"></span></div>
</div></section>

<section class="wrap" id="stories"><div class="hd"><div><h2>Tops stories</h2><p class="sub">Short stories from the family home, each with a lesson at the end.</p></div></div>
<div class="card lead"><img src="../img/new/sec_stories.webp" alt="" loading="lazy"><p><b>Story time with Jiddo…</b>Read them with your children at bedtime, or let them read on their own.</p></div>
<div class="st">{st}</div></section>

<section class="wrap" id="family"><div class="hd"><div><h2>Meet the family</h2><p class="sub">Every riddle has a story with one of them.</p></div></div>
<div class="scr">{fam}</div></section>

<section class="wrap"><div class="hd"><div><h2>Our videos</h2></div></div>
<div class="card vd"><img src="../img/new/sec_videos.webp" alt="" loading="lazy"><div><b style="font-size:22px">Tops Puzzles on YouTube</b><p>Who's the liar? Building riddles? Family challenges, with a new video every week (in Arabic).</p>
<div class="row"><a class="b dk" href="{YT}">▶ Subscribe</a><a class="b lt" href="{TT}">TikTok</a><a class="b lt" href="{IG}">Instagram</a></div></div></div></section>

<section class="wrap fq" id="faq"><div class="hd"><div><h2>Questions</h2></div></div>{faq}</section>

<section class="wrap"><div class="card fin"><h2>Ready for the challenge?</h2><p class="sub">Get Tops Puzzles for free, or start playing in your browser now.</p>
{badges(STORE, "../play/")}</div></section>
<script type="application/ld+json">{ld}</script>
<script>
{{const D={data};const $=i=>document.getElementById(i);
const day=Math.floor((Date.now()-new Date().getTimezoneOffset()*60000)/864e5);
let ri=day%D.r.length,fi=day%D.f.length;
function R(){{$("rq").textContent=D.r[ri][0];$("ra").textContent="Answer: "+D.r[ri][1];$("ra").classList.remove("on");$("rs").textContent="Show answer"}}
function F(){{$("fq").textContent=D.f[fi];$("fc").textContent=(fi+1)+" of "+D.f.length}}
$("rs").onclick=()=>{{const a=$("ra");a.classList.toggle("on");$("rs").textContent=a.classList.contains("on")?"Hide answer":"Show answer"}};
$("rn").onclick=()=>{{ri=(ri+1)%D.r.length;R()}};
$("fn").onclick=()=>{{fi=(fi+1)%D.f.length;F()}};$("fp").onclick=()=>{{fi=(fi-1+D.f.length)%D.f.length;F()}};
R();F();}}
</script>
</main>"""
    os.makedirs(os.path.join(DOCS, "en", "stories"), exist_ok=True)
    out = head(SITE, "index.html", "Tops Puzzles: brain games, riddles and stories for the whole family",
               "Tops Puzzles: free family brain games, a riddle of the day, fun facts and short stories with a lesson. Play in your browser or get the app on Google Play.", "", "").replace("{STORE}", STORE) + body + foot("", YT, IG, TT, FB)
    open(os.path.join(DOCS, "en", "index.html"), "w", encoding="utf-8").write(out)
    urls = ["en/"]
    for i, s in enumerate(STORIES):
        nxt = STORIES[(i + 1) % len(STORIES)]
        paras = "".join(f"<p>{e(p)}</p>" for p in s["body"])
        b = f"""<main class="h2"><div class="sp"><a class="back" href="../#stories">← All stories</a>
<div class="card"><div class="who"><img src="../../img/av/av_{s['who']}.webp" alt=""><h1>{e(s['t'])}</h1></div>
<article>{paras}</article><div class="moral"><span>The lesson</span>{e(s['lesson'])}</div></div>
<div class="card lead" style="margin-top:14px"><img src="../../img/av/av_{nxt['who']}.webp" alt="" style="width:70px;border-radius:50%"><p><b>Next story</b><a href="{nxt['id']}.html" style="color:inherit">{e(nxt['t'])} ›</a></p></div>
<div class="card fin"><h2>The Tops family is waiting for you!</h2><p class="sub">More riddles and games in the app, for free.</p>{badges(STORE, "../../play/")}</div>
</div></main>"""
        page = head(SITE, f"stories/{s['id']}.html", f"{s['t']} | Tops stories", f"A short story for children from the Tops family: {s['t']}. The lesson: {s['lesson']}", "../", f"stories/{s['id']}.html").replace("{STORE}", STORE)
        open(os.path.join(DOCS, "en", "stories", f"{s['id']}.html"), "w", encoding="utf-8").write(page + b + foot("../", YT, IG, TT, FB))
        urls.append(f"en/stories/{s['id']}.html")
    return urls
