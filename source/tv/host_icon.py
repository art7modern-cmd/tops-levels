# أيقونة المضيف (ريموت) docs/tv/ch/i_host.webp بدل التاج: التاج صار للفايز بس
import os,io
from PIL import Image
from playwright.sync_api import sync_playwright
b=lambda x,y,c,r=17:f'<circle cx="{x}" cy="{y+3}" r="{r}" fill="#0f3f8f" opacity=".45"/><circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/><ellipse cx="{x}" cy="{y-r*.4}" rx="{r*.6}" ry="{r*.3}" fill="#fff" opacity=".55"/>'
S=f'''<body style="margin:0"><svg width="256" height="256" viewBox="0 0 256 256"><defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#7cc6ff"/><stop offset=".5" stop-color="#2f8ff0"/><stop offset="1" stop-color="#1b62c9"/></linearGradient></defs>
<path d="M92 30Q128 2 164 30M106 46Q128 28 150 46" fill="none" stroke="#ffb31a" stroke-width="13" stroke-linecap="round"/><g transform="rotate(14 128 150)"><rect x="76" y="58" width="104" height="188" rx="36" fill="#12306e"/><rect x="83" y="64" width="90" height="174" rx="30" fill="url(#g)"/><rect x="91" y="70" width="74" height="26" rx="13" fill="#fff" opacity=".35"/>{b(128,108,"#ff4f5e",20)}{b(107,152,"#ffd23c")}{b(149,152,"#43cf5f")}{b(107,196,"#fff")}{b(149,196,"#fff")}</g></svg>'''
with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':256,'height':256});g.set_content(S);d=g.screenshot(omit_background=True)
i=Image.open(io.BytesIO(d));i=i.crop(i.getbbox());i.thumbnail((180,180));i.save(os.path.dirname(os.path.abspath(__file__))+'/../../docs/tv/ch/i_host.webp',quality=90)
