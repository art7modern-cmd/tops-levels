#!/usr/bin/env python3
"""يبني موقع «ألغاز توبس» في مجلد docs/ (يُنشر عبر GitHub Pages).
- docs/index.html            الصفحة الرئيسية
- docs/recipes/index.html    كل الوصفات
- docs/recipes/<id>.html     صفحة لكل وصفة (مع بيانات Recipe لمحرّك البحث)
- docs/privacy.html          سياسة الخصوصية
- docs/play/                 التطبيق نفسه يعمل من المتصفح (يُنسخ من android/app/src/main/assets)
يُشغَّل تلقائيًا من GitHub Actions عند تغيّر recipes.json أو التطبيق.
"""
import html, json, os, re, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
ASSETS = os.path.join(ROOT, "android/app/src/main/assets")
SITE = "https://topstobe.com/"
STORE = "https://play.google.com/store/apps/details?id=com.niotron.art7modern.tops"
YT = "https://www.youtube.com/@Topstobe"
IG = "https://www.instagram.com/topstobe"
TT = "https://www.tiktok.com/@topstobe"
FB = "https://www.facebook.com/share/1FN9Lg9EiS/"
import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import home_new, home_en
AR_D = str.maketrans("", "")  # الأرقام إنجليزية بكل الموقع متل التطبيق
UNITS = {"م.ك": "ملعقة كبيرة", "م.ص": "ملعقة صغيرة"}
PL = {"حبة": "حبّات", "فص": "فصوص", "رغيف": "أرغفة", "عود": "أعواد", "ورقة": "ورقات", "حزمة": "حزم", "علبة": "علب", "كوب": "أكواب", "ملعقة كبيرة": "ملاعق كبيرة", "ملعقة صغيرة": "ملاعق صغيرة"}
FR = [(0, ""), (.25, "¼"), (1 / 3, "⅓"), (.5, "½"), (2 / 3, "⅔"), (.75, "¾"), (1, "")]

def ar(x): return str(x).translate(AR_D)
def e(x): return html.escape(str(x), quote=True)

def frac(x):
    w = int(x + 1e-9); f = x - w
    b = min(FR, key=lambda c: abs(c[0] - f))
    W = w + 1 if b[0] == 1 else w
    return ((ar(W) if W else "") + b[1]) or "¼"

def qty(q, u):
    if not q: return ""
    if u == "كغ" and q < 1: q, u = q * 1000, "غ"
    if u == "غ": return f"{ar(int(round(q)))} غ"
    U = UNITS.get(u, u)
    return f"{frac(q)} {PL[U] if 3 <= q <= 10 and q == int(q) and U in PL else U}"

def ttime(m):
    h, r = divmod(int(m), 60)
    H = ["", "ساعة", "ساعتان"][h] if h < 3 else f"{ar(h)} ساعات"
    if not h: return f"{ar(m)} دقيقة"
    if not r: return H
    return H + (" ونصف" if r == 30 else " وربع" if r == 15 else f" و{ar(r)} دقيقة")

HEAD = """<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:image" content="{img}"><meta property="og:type" content="website"><meta name="theme-color" content="#2F8CF0">
<link rel="icon" href="{root}img/icon.png"><link rel="apple-touch-icon" href="{root}img/icon.png">
<link rel="stylesheet" href="{root}site.css?v=8">{extra}</head><body>
<header class="top"><a href="{root}" class="brand"><img src="{root}img/logo_tops.webp" alt="ألغاز توبس"></a>
<nav><a href="{root}#games">الألعاب</a><a href="{root}#family">العيلة</a><a href="{root}recipes/">المطبخ</a><a href="{root}games/cards/">البطاقات</a><a href="{root}alghaz/">ألغاز بالصور</a><a href="{root}#stories">القصص</a><a href="{root}#daily">لغز اليوم</a></nav>
<details class="lsel"><summary><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><circle cx="12" cy="12" r="9" fill="none" stroke="currentColor" stroke-width="2"/><ellipse cx="12" cy="12" rx="4" ry="9" fill="none" stroke="currentColor" stroke-width="1.8"/><path d="M3.5 9h17M3.5 15h17" stroke="currentColor" stroke-width="1.8"/></svg><span>العربية</span><i>▾</i></summary><div><a href="{root}" lang="ar" class="on">العربية ✓</a><a href="{root}en/" lang="en">English</a><a href="{root}de/" lang="de">Deutsch</a></div></details></header>
"""
FOOT = """<footer class="ft"><div class="ftw"><a href="{root}" class="ftl"><img src="{root}img/logo_tops.webp" alt="ألغاز توبس"></a>
<p class="ftd">ألغاز وألعاب وقصص ووصفات لكل العيلة، بالعربي ومجانًا.</p>
<div class="fts"><a href="{YT}" aria-label="يوتيوب" style="background:#ff1d3d">{IYT}</a><a href="{TT}" aria-label="تيك توك" style="background:#111">{ITT}</a><a href="{IG}" aria-label="إنستغرام" style="background:linear-gradient(45deg,#f9a825,#e1306c 55%,#833ab4)">{IIG}</a><a href="{FB}" aria-label="فيسبوك" style="background:#1877f2">{IFB}</a></div>
<nav class="ftn"><a href="{root}#games">الألعاب</a><a href="{root}#stories">القصص</a><a href="{root}recipes/">مطبخ العيلة</a><a href="{root}games/cards/">البطاقات</a><a href="{root}app/">التطبيق</a><a href="{root}privacy.html">الخصوصية</a></nav>
<p class="ftc">© 2026 ألغاز توبس • Topstobe</p></div></footer></body></html>"""

SHOP_AT = '<a href="games/cards/">البطاقات</a>'
SHOP = '''<a href="picks/" aria-label="متجر توبس"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" style="vertical-align:-4px;margin-inline-end:4px"><path d="M3 4h2.2l2.1 10.2a1.6 1.6 0 0 0 1.6 1.3h8.4a1.6 1.6 0 0 0 1.6-1.2L21 7.5H6.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="9.5" cy="19.5" r="1.6" fill="currentColor"/><circle cx="17" cy="19.5" r="1.6" fill="currentColor"/></svg>المتجر</a>'''
SHOP_M = '''<a class="mshop" href="picks/" aria-label="متجر توبس"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path d="M3 4h2.2l2.1 10.2a1.6 1.6 0 0 0 1.6 1.3h8.4a1.6 1.6 0 0 0 1.6-1.2L21 7.5H6.2" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><circle cx="9.5" cy="19.5" r="1.6" fill="currentColor"/><circle cx="17" cy="19.5" r="1.6" fill="currentColor"/></svg>المتجر</a>
'''

def page(path, title, desc, body, root, img=None, extra=""):
    url = SITE + path.replace("index.html", "")
    out = HEAD.format(title=e(title), desc=e(desc), url=url, img=img or SITE + "img/og.jpg", root=root, extra=extra, STORE=STORE) + body + FOOT.format(root=root, YT=YT, IG=IG, TT=TT, FB=FB, STORE=STORE, IYT=home_new.ICON["yt"], ITT=home_new.ICON["tt"], IIG=home_new.ICON["ig"], IFB=home_new.ICON["fb"])
    if path == "index.html":  # رابط «متجر توبس» (صفحة docs/picks) بالصفحة الرئيسية
        for a, z in ((SHOP_AT, SHOP + SHOP_AT), ('<details class="lsel">', SHOP_M + '<details class="lsel">'), ('<a href="app/">التطبيق</a>', '<a href="picks/">متجر توبس</a><a href="app/">التطبيق</a>'), ("site.css?v=8", "site.css?v=9")):
            assert a in out, "shop link: " + a
            out = out.replace(a, z, 1)
    full = os.path.join(DOCS, path); os.makedirs(os.path.dirname(full), exist_ok=True)
    out = out.translate(str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789"))  # كل الأرقام إنجليزية
    open(full, "w", encoding="utf-8").write(out)

def load():
    b = json.load(open(os.path.join(ROOT, "site/recipes_builtin.json"), encoding="utf-8"))
    cats, recs = b["cats"], b["recipes"]
    ids = {r["id"] for r in recs}
    try:
        on = json.load(open(os.path.join(ROOT, "recipes.json"), encoding="utf-8")).get("recipes", [])
    except Exception:
        on = []
    for r in on:
        if r.get("id") and r.get("n") and r["id"] not in ids:
            r["online"] = True; recs.append(r); ids.add(r["id"])
    return cats, recs

def dish_img(r):
    """ينسخ صورة الطبق إلى docs/img ويعيد اسمها أو None."""
    src = os.path.join(ASSETS, f"dish_{r['id']}.webp")
    if r.get("img"): src = os.path.join(ROOT, r["img"])
    if not os.path.exists(src): return None
    os.makedirs(os.path.join(DOCS, "img/dish"), exist_ok=True)
    shutil.copy(src, os.path.join(DOCS, f"img/dish/{r['id']}.webp"))
    return f"img/dish/{r['id']}.webp"

def recipe_page(r, cats, img):
    steps = "".join(f"<li><p>{e(s[0])}</p>{f'<span class=tm>⏱ {ttime(s[1])}</span>' if len(s) > 1 and s[1] else ''}</li>" for s in r["st"])
    ings = "".join(f"<li>{f'<b>{qty(g[0], g[1])}</b> ' if g[0] else ''}{e(g[2])}{'' if g[0] else ' <em>(حسب الرغبة)</em>'}</li>" for g in r["ing"])
    cat = cats.get(r["c"], ["", ""])
    title = f"طريقة عمل {r['n']} | مطبخ ماما – ألغاز توبس"
    desc = f"وصفة {r['n']} ({r['o']}) بالمقادير الدقيقة لـ{ar(r['s'])} أشخاص وخطوات سهلة، في {ttime(r['t'])}. {r['tip']}"[:300]
    ld = {"@context": "https://schema.org", "@type": "Recipe", "name": r["n"], "recipeCuisine": r["o"], "recipeCategory": cat[0],
          "recipeYield": f"{r['s']} أشخاص", "totalTime": f"PT{int(r['t'])}M", "description": desc,
          "recipeIngredient": [((re.sub('<[^>]+>', '', qty(g[0], g[1])) + " ") if g[0] else "") + g[2] for g in r["ing"]],
          "recipeInstructions": [{"@type": "HowToStep", "text": s[0]} for s in r["st"]],
          "author": {"@type": "Organization", "name": "ألغاز توبس"}}
    if img: ld["image"] = SITE + img
    extra = f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>'
    body = f"""<main class="rec"><a class="back" href="./">→ كل الوصفات</a>
<div class="rhero">{f'<img src="../{img}" alt="{e(r["n"])}">' if img else f'<span class=emo>{r.get("e","🍽️")}</span>'}</div>
<h1>{e(r['n'])}</h1><div class="tags"><span>📍 {e(r['o'])}</span><span>⏱ {ttime(r['t'])}</span><span>👥 {ar(r['s'])} أشخاص</span><span>📊 {e(r['l'])}</span><span>{cat[1]} {cat[0]}</span></div>
<section class="card"><h2>🧺 المقادير</h2><ul class="ing">{ings}</ul></section>
<section class="card"><h2>👩‍🍳 طريقة التحضير</h2><ol class="steps">{steps}</ol></section>
<section class="card tip"><img src="../img/mom_head.webp" alt=""><div><h3>نصيحة ماما 💡</h3><p>{e(r['tip'])}</p></div></section>
<section class="cta"><h2>📱 كل وصفات «مطبخ ماما» بالتطبيق</h2><p>غيّري عدد الأشخاص والمقادير بتتعدّل لحالها، ومؤقّت لكل خطوة، وقائمة مشتريات بترسليها على واتساب، وطبخة جديدة كل أسبوع.</p><a class="btn" href="{STORE}">▶ حمّلي تطبيق ألغاز توبس مجانًا</a></section></main>"""
    page(f"recipes/{r['id']}.html", title, desc, body, "../", SITE + img if img else None, extra)

FAMILY = [("tops", "توبس", "بطل الألغاز. لا يفارق نظارته الزرقاء ولا عدسته المكبّرة 🔍"),
          ("jiddo", "جدو", "حكيم البيت، يحب الشاي والكتب القديمة… ويضيّع نظارته دائمًا!"),
          ("teta", "تيتا", "أطيب قلب وأطيب حلويات، وصاحبة «عصاير تيتا» 🧃"),
          ("mom", "ماما", "ملكة المطبخ، عندها وصفة لكل يوم 🍲"),
          ("dad", "بابا", "مرح وطيّب، لا يترك جريدته ولا كاسة الشاي ☕"),
          ("sami", "سامي", "8 سنين، يحب الكرة والمغامرات ⚽"),
          ("lulu", "لولو", "7 سنين، أخت سامي، تحب الرسم ودبدوبها 🧸"),
          ("ziad", "زياد", "ابن العم، يحب ألعاب الفيديو والطيارات الورقية 🪁"),
          ("uncle", "عمّو", "صاحب المقالب… انتبه منه! 😜"),
          ("neighbor", "الجارة", "تعرف أخبار الحارة كلها قبل الجميع 😄")]
GAMES = [("case", "ألغاز عيلتنا", "🕵️", "جدو ضيّع نظارته، والمصعد علق… حرّك الأغراض، اكبس الأزرار، وحلّ اللغز مع العيلة.", "الأقوى", None),
         ("cases", "قضايا عيلتنا", "🔍", "مين أكل الكنافة؟ اقرأ كلام كل واحد، رتّب الأماكن، واكتشف الفاعل. مراحل بلا نهاية!", "جديد", "games/cases/"),
         ("juice", "عصاير تيتا", "🧃", "رتّب ألوان العصير في القناني، مع قناني مجمّدة ومراحل ألغاز ❓ تزداد متعة كل مرة.", "جديد", "games/juice/"),
         ("g1", "خمّن البلد", "🌍", "أعلام وعواصم وخرائط من كل العالم، من السهل للخبير.", None, None)]
MORE = [("🧠", "سؤال وجواب", "ديني، علوم، تاريخ، ألغاز… أربعة مستويات."),
        ("😜", "خمّن الإيموجي", "أكلات ومهن وأمثال بالإيموجي."),
        ("🎈", "ألعاب سريعة", "بالونات، ذاكرة، حساب، وتمرين العقل."),
        ("🕌", "ركن الصغار", "الوضوء والصلاة وجلسة مع جدو."),
        ("🏆", "دوري أسبوعي", "اجمع النقاط وتنافس مع العيلة."),
        ("🎁", "هدية كل يوم", "عملات وصور شخصيات وإطارات فخمة.")]
FAQ = [("هل التطبيق مجاني؟", "نعم، ألغاز Tops مجاني بالكامل، وتقدر تلعب من المتصفح كمان."),
       ("هل يعمل على الآيفون؟", "التطبيق متوفر على أندرويد من Google Play. على الآيفون أو الكمبيوتر اضغط «العب من المتصفح»، ومن Safari اختر «إضافة إلى الشاشة الرئيسية» ليصير مثل التطبيق."),
       ("هل أحتاج إلى حساب؟", "لا. اكتب اسمك واختر صورتك وابدأ اللعب مباشرة."),
       ("هل هو مناسب للأطفال؟", "نعم، كل المحتوى عائلي، وفيه «ركن الصغار» لتعلّم الوضوء والصلاة مع جدو."),
       ("كيف تصل الألغاز الجديدة؟", "نضيف ألغازًا ووصفات وألعابًا جديدة باستمرار، وتصلك تلقائيًا عند فتح التطبيق وأنت متصل بالإنترنت."),
       ("كيف أتواصل معكم؟", "راسلنا على Topsworld.dev@gmail.com، ويسعدنا سماع أفكارك وملاحظاتك.")]

def home_body(latest):
    shots = ["home", "cases", "juice", "case", "kitchen", "g1", "cards"]
    shot_names = {"home": "الرئيسية", "cases": "قضايا عيلتنا", "juice": "عصاير تيتا", "case": "ألغاز عيلتنا", "kitchen": "مطبخ العيلة", "g1": "خمّن البلد", "cards": "بطاقات بكلماتك"}
    gcards = ""
    for k, t, emo, d, tag, link in GAMES:
        tg = f'<i class="tag{" hot" if tag == "جديد" else ""}">{tag}</i>' if tag else ""
        btn = f'<a class="btn sm" href="{link}">▶ العب الآن على الموقع</a>' if link else f'<a class="btn sm white" href="{STORE}">📱 في التطبيق</a>'
        gcards += f'<article class="game">{tg}<div class="ph"><img src="img/shots/{k}.webp" alt="{e(t)}" loading="lazy"></div><div class="gt"><h3>{emo} {e(t)}</h3><p>{e(d)}</p>{btn}</div></article>'
    more = "".join(f'<div class="mini"><b>{x}</b><h4>{e(t)}</h4><p>{e(d)}</p></div>' for x, t, d in MORE)
    fam = "".join(f'<div class="mem"><img src="img/av/av_{k}.webp" alt="{e(n)}" loading="lazy"><h4>{e(n)}</h4><p>{e(d)}</p></div>' for k, n, d in FAMILY)
    gal = "".join(f'<figure><div class="phone"><img src="img/shots/{k}.webp" alt="{shot_names[k]}" loading="lazy"></div><figcaption>{shot_names[k]}</figcaption></figure>' for k in shots)
    faq = "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in FAQ)
    ld = json.dumps({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}, ensure_ascii=False)
    app_ld = json.dumps({"@context": "https://schema.org", "@type": "MobileApplication", "name": "ألغاز Tops", "operatingSystem": "Android", "applicationCategory": "GameApplication", "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"}, "url": SITE, "installUrl": STORE, "inLanguage": "ar"}, ensure_ascii=False)
    return f"""<main class="home">
<section class="hero"><div class="sky"><i></i><i></i><i></i></div>
 <div class="ht"><span class="pill">🎉 جديد: قضايا عيلتنا وعصاير تيتا</span>
  <h1>ألغاز <em>Tops</em><br><span>ألعاب ذكاء لكل العيلة</span></h1>
  <p>حلّ الألغاز مع توبس وعيلته، اكتشف الفاعل في «قضايا عيلتنا»، رتّب «عصاير تيتا»، واطبخ مع ماما. تطبيق عربي مجاني، بدون حساب.</p>
  <div class="hb"><a class="btn big" href="{STORE}"><span class="gp">▶</span> حمّل من Google Play</a><a class="btn big blue" href="play/">🎮 العب من المتصفح</a></div>
  <small>📱 أندرويد من Google Play • الآيفون والكمبيوتر من المتصفح</small></div>
 <div class="hv"><div class="phone p1"><img src="img/shots/home.webp" alt="الشاشة الرئيسية في ألغاز Tops"></div><div class="phone p2"><img src="img/shots/cases.webp" alt="قضايا عيلتنا"></div>
  <img class="fl f1" src="img/av/av_tops.webp" alt=""><img class="fl f2" src="img/av/av_teta.webp" alt=""><img class="fl f3" src="img/av/av_jiddo.webp" alt=""></div></section>
<section class="trust"><span>✅ مجاني بالكامل</span><span>🗣️ بالعربي</span><span>👨‍👩‍👧 لكل الأعمار</span><span>🔒 بدون حساب</span><span>✨ ألغاز جديدة باستمرار</span></section>

<section id="games" class="blk"><h2 class="st">🎮 الألعاب</h2><p class="sd">ألعاب ذكاء وألغاز بشخصيات العيلة، وبعضها تقدر تلعبه هنا على الموقع مباشرة!</p>
<div class="games">{gcards}</div><div class="minis">{more}</div></section>

<section class="blk cardsx"><div class="cx"><div><span class="pill y">✍️ جديد</span><h2>بطاقات بكلماتك</h2><p>اكتب جملتك، اختر الستايل الذي يعجبك (مرِح أو ديني وجمعة)، وشاركها مع أحبابك على واتساب وإنستغرام. أكثر من 100 جملة جاهزة!</p>
<a class="btn big" href="games/cards/">✍️ اصنع بطاقتك الآن</a></div><div class="phone"><img src="img/shots/cards.webp" alt="بطاقات بكلماتك" loading="lazy"></div></div></section>

<section id="family" class="blk"><h2 class="st">👨‍👩‍👧‍👦 تعرّف على عيلة توبس</h2><p class="sd">كل لغز فيه قصة مع واحد من العيلة… مين المفضّل عندك؟</p><div class="fam">{fam}</div></section>

<section class="blk tour"><h2 class="st">📱 جولة في التطبيق</h2><div class="gal">{gal}</div></section>

<section class="blk"><h2 class="st">🍲 من مطبخ العيلة</h2><p class="sd">وصفات بيتية مجرّبة من كل البيوت العربية، بمقادير دقيقة وخطوات سهلة.</p><div class="grid">{latest}</div><p class="more"><a class="btn white" href="recipes/">كل الوصفات ◀</a></p></section>

<section class="blk yt"><div><h2>🎬 ألغاز توبس على يوتيوب</h2><p>فيديوهات ألغاز جديدة كل أسبوع: مين الكذّاب؟ وين راح الدينار؟ وتحدّيات للعيلة كلها.</p>
<div class="hb"><a class="btn red" href="{YT}">▶ اشترك بالقناة</a><a class="btn white" href="{IG}">📷 إنستغرام</a></div></div><img src="img/av/av_tops.webp" alt=""></section>

<section id="faq" class="blk"><h2 class="st">❓ أسئلة شائعة</h2><div class="faq">{faq}</div></section>

<section class="final"><h2>جاهز للتحدّي؟ 🧩</h2><p>حمّل ألغاز Tops مجانًا، أو ابدأ اللعب الآن من المتصفح.</p><div class="hb"><a class="btn big" href="{STORE}">▶ حمّل من Google Play</a><a class="btn big blue" href="play/">🎮 العب من المتصفح</a></div></section>
<script type="application/ld+json">{ld}</script><script type="application/ld+json">{app_ld}</script>
</main>"""


def main():
    os.makedirs(DOCS, exist_ok=True)
    # الصور والخط والأيقونات
    os.makedirs(os.path.join(DOCS, "img"), exist_ok=True)
    for f in ["logo.webp", "family_selfie.webp", "mom_head.webp", "mom_wave.webp", "kitchen_bg.webp"]:
        if os.path.exists(os.path.join(ASSETS, f)): shutil.copy(os.path.join(ASSETS, f), os.path.join(DOCS, "img", f))
    shutil.copy(os.path.join(ROOT, "site/site.css"), os.path.join(DOCS, "site.css"))
    for sub in ("shots", "av", "fonts"):
        os.makedirs(os.path.join(DOCS, "img" if sub != "fonts" else "", sub), exist_ok=True)
        for f in os.listdir(os.path.join(ROOT, "site", sub)):
            shutil.copy(os.path.join(ROOT, "site", sub, f), os.path.join(DOCS, "img" if sub != "fonts" else "", sub, f))
    # ألعاب بتنلعب من الموقع (عصاير تيتا، قضايا عيلتنا، بطاقات بكلماتك)
    g = os.path.join(ROOT, "site/games")
    if os.path.isdir(g):
        shutil.rmtree(os.path.join(DOCS, "games"), ignore_errors=True); shutil.copytree(g, os.path.join(DOCS, "games"))
        home_new.gate_games(DOCS, STORE)
    for f in ["icon.png", "og.jpg"]:
        if os.path.exists(os.path.join(ROOT, "site", f)): shutil.copy(os.path.join(ROOT, "site", f), os.path.join(DOCS, "img", f))
    # التطبيق من المتصفح
    play = os.path.join(DOCS, "play")
    if os.path.isdir(ASSETS):
        shutil.rmtree(play, ignore_errors=True); shutil.copytree(ASSETS, play)
        shutil.copy(os.path.join(ROOT, "site/manifest.webmanifest"), os.path.join(play, "manifest.webmanifest"))
        shutil.copy(os.path.join(ROOT, "site/icon.png"), os.path.join(play, "icon.png"))
        # نسخة المتصفح تبقى عربية لحد ما تخلص ترجمة التطبيق كاملة؛ بعدها يُحذف هذا السطر
        i18 = os.path.join(play, "i18n.js"); tx = open(i18, encoding="utf-8").read(); k = 'if((s.players||[]).length)return"ar";'
        assert k in tx; open(i18, "w", encoding="utf-8").write(tx.replace(k, '{const q=new URLSearchParams(location.search).get("lang");if(LANGS.includes(q))return q}return"ar"; /* الموقع: ?lang=en|de من الصفحات الأجنبية */', 1))
        ix = open(os.path.join(play, "index.html"), encoding="utf-8").read()
        if "manifest.webmanifest" not in ix:
            ix = ix.replace("<head>", '<head><link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon.png"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="ألغاز توبس"><meta name="theme-color" content="#2F8CF0">', 1)
        # الكمبيوتر والتابلت: التطبيق بيكبر مع الشاشة (بس بنسخة الموقع)
        dcss = open(os.path.join(ROOT, "site/play_desktop.css"), encoding="utf-8").read()
        if "play_desktop" not in ix:
            ix = ix.replace("</head>", '<style id="play_desktop">' + dcss + "</style></head>", 1)
        open(os.path.join(play, "index.html"), "w", encoding="utf-8").write(ix)
    cats, recs = load()
    cards = []
    for r in recs:
        img = dish_img(r)
        recipe_page(r, cats, img)
        cards.append((r, img))
    def card(r, img, pre):
        pic = f'<img src="{pre}{img}" alt="" loading="lazy">' if img else f'<span class=emo>{r.get("e","🍽️")}</span>'
        new = '<i class="new">جديد ✨</i>' if r.get("online") else ""
        return f'<a class="rc" href="{pre}recipes/{r["id"]}.html">{new}{pic}<b>{e(r["n"])}</b><small>{e(r["o"])} • {ttime(r["t"])}</small></a>'
    # كل الوصفات
    secs = ""
    for k, (cn, ce) in cats.items():
        items = "".join(card(r, img, "../").replace('href="../recipes/', 'href="') for r, img in cards if r["c"] == k)
        if items: secs += f'<h2 class="sec">{ce} {cn}</h2><div class="grid">{items}</div>'
    page("recipes/index.html", "مطبخ ماما: وصفات عربية مجرّبة بمقادير دقيقة | ألغاز توبس",
         "وصفات من سوريا وفلسطين ولبنان والمغرب والخليج ومصر: مقلوبة، كبسة، ملوخية، كبة، فتوش، حريرة، حلويات… بمقادير دقيقة وخطوات سهلة.",
         f'<main><section class="khero"><img src="../img/mom_wave.webp" alt=""><div><h1>🍲 مطبخ العيلة</h1><p>وصفات بيتية مجرّبة من كل البيوت العربية، بمقادير دقيقة وخطوات سهلة.</p></div></section>{secs}</main>', "../")
    # الرئيسية
    latest = "".join(card(r, img, "") for r, img in (cards[::-1][:8]))
    rps = "".join(f'<a class="card rp" href="recipes/{r["id"]}.html">' + (f'<img src="{img}" alt="" loading="lazy">' if img else f'<span class="emo">{r.get("e","🍽️")}</span>') + f'<b>{e(r["n"])}</b><small>{e(r["o"])} • {ttime(r["t"])}</small></a>' for r, img in cards[::-1][:10])
    riddle_urls, rids = home_new.riddle_pages(page, STORE, ROOT, DOCS)
    body = home_new.home(STORE, YT, IG, TT, FB, FAMILY, FAQ, rps, rids)
    for f in os.listdir(os.path.join(ROOT, "site/new")):
        os.makedirs(os.path.join(DOCS, "img/new"), exist_ok=True); shutil.copy(os.path.join(ROOT, "site/new", f), os.path.join(DOCS, "img/new", f))
    shutil.copy(os.path.join(ROOT, "site/home.css"), os.path.join(DOCS, "home.css"))
    shutil.copy(os.path.join(ROOT, "site/logo_tops.webp"), os.path.join(DOCS, "img/logo_tops.webp"))
    story_urls = home_new.story_pages(page, STORE)
    story_urls += home_en.build(DOCS, SITE, STORE, YT, IG, TT, FB)
    story_urls += riddle_urls
    page("index.html", "ألغاز Tops: ألغاز وألعاب ذكاء ووصفات لكل العيلة",
         "تطبيق ألغاز Tops المجاني بالعربي: ألغاز عيلتنا، قضايا عيلتنا، عصاير تيتا، خمّن البلد، سؤال وجواب، ركن الصغار، ومطبخ العيلة بوصفات مجرّبة. العب من المتصفح أو حمّله من Google Play.", body, "", None, '<link rel="stylesheet" href="home.css?v=12"><link rel="alternate" hreflang="ar" href="https://topstobe.com/"><link rel="alternate" hreflang="en" href="https://topstobe.com/en/"><link rel="alternate" hreflang="de" href="https://topstobe.com/de/"><link rel="alternate" hreflang="x-default" href="https://topstobe.com/">')
    # صفحة التحميل القصيرة topstobe.com/app: هادية ومختلفة عن الموقع، زرّين بس
    app_html = f"""<!DOCTYPE html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>حمّل ألغاز Tops مجانًا</title><meta name="description" content="حمّل تطبيق ألغاز Tops المجاني من Google Play، أو العب على الآيفون من المتصفح.">
<link rel="canonical" href="{SITE}app/"><meta property="og:title" content="ألغاز Tops"><meta property="og:description" content="ألعاب ذكاء لكل العيلة • مجاني"><meta property="og:image" content="{SITE}img/og.jpg">
<meta name="theme-color" content="#121a3d"><link rel="icon" href="../img/icon.png"><link rel="apple-touch-icon" href="../img/icon.png">
<style>
@font-face{{font-family:Baloo;src:url(../fonts/BalooBhaijaan2-Medium.ttf);font-weight:500;font-display:swap}}
@font-face{{font-family:Baloo;src:url(../fonts/BalooBhaijaan2-ExtraBold.ttf);font-weight:800;font-display:swap}}
*{{box-sizing:border-box;margin:0}}
html,body{{height:100%}}
body{{font-family:Baloo,system-ui,sans-serif;background:radial-gradient(120% 70% at 50% 0%,#22306a 0%,#121a3d 60%,#0d1330 100%);color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:32px 22px;min-height:100svh;text-align:center}}
main{{width:100%;max-width:360px;display:flex;flex-direction:column;align-items:center}}
.ic{{width:116px;height:116px;border-radius:28px;box-shadow:0 14px 40px #0008,0 0 0 1px #ffffff1a;animation:in .7s cubic-bezier(.2,.9,.3,1.2) both}}
h1{{font-size:32px;font-weight:800;margin-top:20px;line-height:1.2}}
p{{font-weight:500;color:#aab4dc;font-size:16px;margin-top:4px}}
.btns{{width:100%;display:flex;flex-direction:column;gap:12px;margin-top:34px}}
a.b{{display:flex;align-items:center;justify-content:center;gap:10px;width:100%;padding:15px 18px;border-radius:18px;text-decoration:none;font-weight:800;font-size:19px;transition:transform .15s,background .2s}}
a.b:active{{transform:scale(.97)}}
.dl{{background:#fff;color:#121a3d;box-shadow:0 8px 24px #0006}}
.dl svg{{width:20px;height:20px}}
.ip{{background:transparent;color:#fff;border:2px solid #ffffff40}}
.ip:hover{{background:#ffffff12}}
small{{display:block;color:#8a94c0;font-weight:500;font-size:13px;margin-top:-4px}}
footer{{margin-top:44px}}footer a{{color:#6f79a8;font-weight:500;font-size:14px;text-decoration:none}}
@keyframes in{{from{{opacity:0;transform:scale(.8)}}}}
.bdg{{display:flex;gap:10px;justify-content:center}}
.bdg a{{direction:ltr;display:flex;align-items:center;gap:7px;background:#000;color:#fff;border:1px solid #a6a6a6;border-radius:10px;padding:5px 12px 5px 9px;flex:0 1 168px;height:50px;text-decoration:none;box-shadow:0 6px 18px #0005}}
.bdg svg{{width:24px;height:24px;flex:none}}.bdg span{{display:flex;flex-direction:column;align-items:flex-start;line-height:1.1;white-space:nowrap}}
.bdg small{{font-size:10px;font-weight:500;direction:rtl;color:#fff;margin:0}}.bdg b{{font-family:"Segoe UI",Roboto,Helvetica,Arial,sans-serif;font-size:17px;font-weight:500}}.bdg b.ar{{font-family:inherit;font-size:16px;font-weight:800;direction:rtl}}
</style></head><body><main>
<img class="ic" src="../img/icon.png" alt="ألغاز Tops">
<h1>ألغاز Tops</h1>
<p>ألعاب ذكاء لكل العيلة • مجاني</p>
<div class="btns">{home_new.badges(STORE, "../play/")}</div>
<footer><a href="../">topstobe.com</a></footer>
</main></body></html>"""
    os.makedirs(os.path.join(DOCS, "app"), exist_ok=True)
    open(os.path.join(DOCS, "app", "index.html"), "w", encoding="utf-8").write(app_html)
    # الخصوصية
    pv = open(os.path.join(ROOT, "privacy.html"), encoding="utf-8").read()
    m = re.search(r"<main>(.*)</main>", pv, re.S)
    page("privacy.html", "سياسة الخصوصية | ألغاز توبس", "سياسة الخصوصية لتطبيق ألغاز توبس", f'<main class="pv">{m.group(1) if m else ""}</main>', "")
    # خريطة الموقع
    urls = [SITE, SITE + "app/", SITE + "recipes/", SITE + "play/", SITE + "games/juice/", SITE + "games/cases/", SITE + "games/cards/", SITE + "privacy.html"] + [SITE + u for u in story_urls] + [SITE + f"recipes/{r['id']}.html" for r, _ in cards]
    open(os.path.join(DOCS, "sitemap.xml"), "w").write('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{u}</loc></url>" for u in urls) + "</urlset>")
    open(os.path.join(DOCS, "robots.txt"), "w").write(f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n")
    open(os.path.join(DOCS, ".nojekyll"), "w").write("")
    print("site built:", len(cards), "recipes")

if __name__ == "__main__":
    main()
