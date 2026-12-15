# -*- coding: utf-8 -*-
"""HTML for every overlay: logo badge, name plate, subtitle chunk, hadith card, end card."""

W, H = 1080, 1920

UMBRELLA = """
<svg viewBox="0 0 200 130" xmlns="http://www.w3.org/2000/svg" style="{style}">
 <defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1">
  <stop offset="0" stop-color="#e7cd8a"/><stop offset="1" stop-color="#b8903a"/></linearGradient></defs>
 <path d="M8,62 Q100,4 192,62 Q169,49 146,62 Q123,49 100,62 Q77,49 54,62 Q31,49 8,62 Z" fill="url(#g)"/>
 <path d="M100,16 L54,60 M100,16 L146,60 M100,16 L100,62" stroke="#9c7a2e" stroke-width="1.6" fill="none" opacity=".7"/>
 <rect x="97.5" y="14" width="5" height="112" rx="2" fill="url(#g)"/>
 <path d="M100,2 L105,10 L100,18 L95,10 Z" fill="#c9a24a"/>
 <rect x="88" y="122" width="24" height="5" rx="2" fill="#b8903a"/>
</svg>"""


def umbrella(style):
    return UMBRELLA.replace("{style}", style)


def logo_block(size):
    """The full logo, `size` px wide square, cream circle with thin gold ring."""
    s = size / 400
    return f"""
<div style="width:{size}px;height:{size}px;border-radius:50%;background:var(--cream);
  border:{max(2, 5*s):.1f}px solid var(--gold);box-shadow:0 0 0 {max(1, 3*s):.1f}px rgba(246,239,223,.55) inset;
  display:flex;flex-direction:column;align-items:center;justify-content:center;">
  {umbrella(f"width:{200*s}px;height:{130*s}px;margin-top:{-14*s}px")}
  <div style="font-family:Amiri;font-weight:700;color:var(--green);font-size:{104*s}px;line-height:1;margin-top:{-6*s}px" dir="rtl">صدقة</div>
  <div style="display:flex;align-items:center;gap:{8*s}px;margin:{10*s}px 0 {8*s}px">
    <span style="width:{80*s}px;height:{2.5*s}px;background:var(--gold)"></span>
    <span style="width:{12*s}px;height:{12*s}px;background:var(--gold);transform:rotate(45deg)"></span>
    <span style="width:{80*s}px;height:{2.5*s}px;background:var(--gold)"></span>
  </div>
  <div style="font-family:Lora;font-weight:600;color:var(--green);font-size:{30*s}px;letter-spacing:{3*s}px">ВАША САДАКА</div>
  <div style="font-family:Lora;font-weight:600;color:var(--gold);font-size:{21*s}px;letter-spacing:{2.5*s}px;margin-top:{4*s}px">НА СВЯТЫХ ЗЕМЛЯХ</div>
</div>"""


def badge():
    return dict(w=200, h=200, html=f'<div style="padding:4px">{logo_block(192)}</div>')


def plate(line1, line2):
    return dict(w=W, h=150, html=f"""
<div style="width:{W}px;height:150px;display:flex;justify-content:center;align-items:center">
 <div style="padding:16px 40px;border-radius:18px;background:rgba(10,40,30,.62);border:1.5px solid rgba(201,162,74,.75);
   text-align:center;backdrop-filter:blur(2px)">
  <div style="font-family:Lora;font-weight:600;color:var(--cream);font-size:33px;line-height:1.25">{line1}</div>
  <div style="font-family:Lora;font-style:italic;color:var(--gold2);font-size:27px;line-height:1.3;margin-top:4px">{line2}</div>
 </div></div>""")


def subtitle(text):
    text = text.replace("ﷺ", '<span style="font-family:Amiri;font-weight:400;color:#f0d68f;font-size:1.25em;text-shadow:0 2px 4px rgba(0,0,0,.9)">ﷺ</span>')
    return dict(w=W, h=330, html=f"""
<div style="width:{W}px;height:330px;display:flex;justify-content:center;align-items:center;padding:0 70px">
 <div style="font-family:Lora,Amiri;font-weight:600;color:#fffaf0;font-size:60px;line-height:1.22;text-align:center;
   text-shadow:0 2px 3px rgba(0,0,0,.85),0 0 22px rgba(0,0,0,.65),0 0 46px rgba(0,0,0,.45)">{text}</div>
</div>""")


def hadith_card(ar, ru, src):
    return dict(w=W, h=H, html=f"""
<div style="width:{W}px;height:{H}px;display:flex;align-items:center;justify-content:center">
 <div style="width:930px;padding:70px 64px 60px;border-radius:36px;background:rgba(8,36,27,.78);
   border:2px solid rgba(201,162,74,.9);box-shadow:0 0 0 10px rgba(201,162,74,.12);text-align:center;position:relative">
  <div style="position:absolute;top:-26px;left:50%;width:52px;height:52px;margin-left:-26px;background:#0b2e23;border:2px solid var(--gold);transform:rotate(45deg)"></div>
  <div dir="rtl" style="font-family:Amiri;font-weight:700;color:var(--gold2);font-size:62px;line-height:1.75">{ar}</div>
  <div style="width:220px;height:2px;margin:34px auto;background:linear-gradient(90deg,transparent,var(--gold),transparent)"></div>
  <div style="font-family:Lora;color:var(--cream);font-size:47px;line-height:1.38">{ru}</div>
  <div style="font-family:Lora;font-style:italic;color:var(--gold);font-size:36px;margin-top:34px">{src}</div>
 </div></div>""")


def end_card(dua_ar, dua_ru):
    star = """<svg viewBox="0 0 100 100" style="width:70px;height:70px"><g fill="none" stroke="#c9a24a" stroke-width="3">
      <rect x="22" y="22" width="56" height="56"/><rect x="22" y="22" width="56" height="56" transform="rotate(45 50 50)"/></g></svg>"""
    return dict(w=W, h=H, html=f"""
<div style="width:{W}px;height:{H}px;background:radial-gradient(circle at 50% 40%,#fbf6ea 0%,#f3e9d2 60%,#e9dcbc 100%);
  display:flex;flex-direction:column;align-items:center;justify-content:center;position:relative">
 <div style="position:absolute;inset:40px;border:2px solid rgba(201,162,74,.6);border-radius:28px"></div>
 <div style="position:absolute;inset:54px;border:1px solid rgba(201,162,74,.35);border-radius:20px"></div>
 {logo_block(560)}
 <div style="margin-top:70px">{star}</div>
 <div dir="rtl" style="font-family:Amiri;font-weight:700;color:var(--green);font-size:66px;margin-top:26px">{dua_ar}</div>
 <div style="font-family:Lora;font-style:italic;color:#7a6330;font-size:40px;margin-top:10px;text-align:center;padding:0 120px">{dua_ru}</div>
 <div style="font-family:Lora;font-weight:600;color:var(--green);font-size:34px;letter-spacing:2px;margin-top:70px">@vasha_sadaka</div>
</div>""")
