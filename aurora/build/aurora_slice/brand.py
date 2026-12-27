"""The brand law, applied at the door: what the stack serves is branded here, the mockup file is not edited.

1. Fonts come from this stack only. Only these faces exist: Inter 500, Inter 600, and DM Mono. A style that
   asks for Inter 400 or 700 therefore draws with 500 or 600, and written weights are rewritten to match.
2. The page's content security policy names no outside host, so the browser refuses one even if code asks.
3. The font names below are the only files served without sign-in (a font request carries no token).
4. Copy fixes are listed one by one. A fix whose text is gone stops the server: fix the list, do not skip it.
"""
import os, re

FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
TYPES = {"inter-latin.woff2": "font/woff2", "inter-latin-ext.woff2": "font/woff2",
         "inter-cyrillic.woff2": "font/woff2", "inter-cyrillic-ext.woff2": "font/woff2",
         "DMMono-Regular.ttf": "font/ttf", "DejaVuSans.ttf": "font/ttf", "DejaVuSans-Bold.ttf": "font/ttf"}
CSP = ("default-src 'self' data: blob:; script-src 'self' 'unsafe-inline' 'unsafe-eval' blob:; "
       "style-src 'self' 'unsafe-inline'; font-src 'self' data:; connect-src 'self'; form-action 'self'; "
       "frame-ancestors 'none'; object-src 'none'; base-uri 'none'")

LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
EXT = "U+0100-02BA,U+1E00-1E9F,U+1EF2-1EFF,U+20A0-20AB,U+20AD-20C0,U+2113,U+2C60-2C7F,U+A720-A7FF"
CYR = "U+0301,U+0400-045F,U+0490-0491,U+04B0-04B1,U+2116"
CYREXT = "U+0460-052F,U+1C80-1C8A,U+20B4,U+2DE0-2DFF,U+A640-A69F,U+FE2E-FE2F"
RANGES = (LATIN, EXT, CYR, CYREXT)
# Inter and DM Mono have no Arabic letters. DejaVu Sans (free to sell, fonts/LICENSE-dejavu.txt) draws them, under the
# same family names, so every style that asks for Inter or DM Mono gets a face this stack serves.
ARABIC = "U+0600-06FF,U+0750-077F,U+08A0-08FF,U+FB50-FDFF,U+FE70-FEFF"

def _face(family, weight, name, span):
    return ("@font-face{font-family:'%s';font-style:normal;font-weight:%s;font-display:swap;"
            "src:url('/fonts/%s')%s}" % (family, weight, name, ";unicode-range:" + span if span else ""))

def _script(name):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), name), "rb") as f:
        return f.read()

def style():
    faces = [_face("Inter", w, n, s) for w in (500, 600)
             for n, s in (("inter-latin.woff2", LATIN), ("inter-latin-ext.woff2", EXT),
                          ("inter-cyrillic.woff2", CYR), ("inter-cyrillic-ext.woff2", CYREXT))]
    faces.append(_face("DM Mono", 400, "DMMono-Regular.ttf", ""))
    # listed after the Latin faces: the later face wins for the letters both ranges name
    for family, weight, name in (("Inter", 500, "DejaVuSans.ttf"), ("Inter", 600, "DejaVuSans-Bold.ttf"), ("DM Mono", 400, "DejaVuSans.ttf")):
        faces.append(_face(family, weight, name, ARABIC))
    return ("<style id=\"aurora-brand\">" + "".join(faces) +
            "body,input,button,select,textarea{font-weight:500}"
            "b,strong,h1,h2,h3,h4,h5,h6,th{font-weight:600!important}"
            "[data-langswitch]{font:600 13px Inter,sans-serif}.langfix{position:fixed;top:12px;inset-inline-end:12px;"
            "min-width:40px;min-height:36px;border-radius:8px;border:1px solid #333a48;background:#141821;color:#eef0f4;cursor:pointer}"
            "html[dir=rtl] [data-user]{unicode-bidi:isolate}"
            "html[dir=rtl] .mono{direction:ltr;unicode-bidi:isolate}html[dir=rtl] .win .uc-ev{direction:ltr}html[dir=rtl] .win .fl-f{flex-wrap:wrap}"
            "html[dir=rtl] .wb .tt .fvr{margin-left:0;margin-right:auto}"
            "@media (max-width:760px){html[dir=rtl] .win .wb .tt{gap:6px}#bar #clock{min-width:max-content}[data-live=ledger] .row>span:last-child{flex:none}html[dir=rtl] .pj-ck{min-width:max-content;flex:none}html[dir=rtl] .mono[data-type]{direction:rtl}.uc-ct[dir=rtl]{font-family:Inter,sans-serif!important}}"
            # 360 px: the Ask title bar, its List and Board switch, and the chip row under the Ask box
            "@media (max-width:400px){.win .wb .tt .fvr{gap:4px;margin-inline:0}.win .wb .tt .fvs{padding:2px}.win .wb .tt .fvs button{padding:6px}.win .pj-ar{flex-wrap:wrap}.win .pj-arh{white-space:normal}}"
            # phones: both side lists become icon rails (names stay for screen readers), so the content gets the width
            "@media (max-width:480px){.au-side{width:46px;padding:8px 4px}.au-side .au-h{display:none}"
            ".au-side .au-it,.au-side .au-it.sub{grid-template-columns:1fr;padding:0;justify-items:center;position:relative}"
            ".au-side .au-l,.st-side .st-si>span:not(.st-bdg){position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}"
            ".au-side .au-n{position:absolute;top:0;inset-inline-end:0;padding:2px 4px}.au-side .au-n:not(.hot){display:none}"
            ".au-side .au-teach{font-size:0;gap:0}.win .wb .tt .au-crumb{display:none}"
            ".win .st-wrap{grid-template-columns:44px minmax(0,1fr);background:none}.st-side{padding:8px 3px}.st-side .st-si{justify-content:center;padding:8px 0}.st-side .st-bdg{display:none}"
            ".st-main{padding:0 8px 20px}.st-top{margin:0 -8px;padding-inline:8px}.st-top *{flex-wrap:wrap}"
            ".win .st-row{display:flex;flex-direction:column;align-items:stretch}.win .st-ctl{max-width:100%;flex-wrap:wrap}.win .st-ctl *{max-width:100%;flex-wrap:wrap}"
            ".win .st-ov{display:block}.win .st-leg,.win .st-meta{flex-wrap:wrap}.win [data-live] .row{flex-wrap:wrap}.win .themes{grid-template-columns:minmax(0,1fr)}.win .themes .th{min-width:0;width:100%}.win [data-aset-row]{flex-wrap:wrap}.win [data-aset-row] select{max-width:100%}#gate b.mono{overflow-wrap:anywhere}.win [data-live] p bdi{white-space:break-spaces}.win .st-wsc{flex-wrap:wrap}.win .st-wsc .st-wst{flex:1 1 100%;min-width:0}.win bdi,.toast,.toast *{overflow-wrap:anywhere}}"
            "@media (max-width:340px){#bar #clock,#bar #addW,#bar #snd{display:none}#bar .r>*{flex-shrink:0}#bar .r{gap:2px}#bar .r .ib,#bar .r .srch{flex:0 0 24px;width:24px;min-width:0;padding:0}}"
            "@media (max-width:480px){.win .adc-hd,.win .uc-ctb,.win .wt-bpt,.win .wt-tah,.win .wz2-ft,.win .sx-abar,.win .pj-crumb,.win .wt-crumb,.win .wt-stat,.win .uc-lt{flex-wrap:wrap;height:auto;min-height:0}.win .wt-bpt>button{flex:none}.win .wt-crumb>span,.win .wt-stat>span,.win .sx-abar>span,.win .wt-cont>span,.win .pj-crumb>span,.win .wt-tab1>span{min-width:0;overflow-wrap:anywhere}.win .sx-abar .mono,.win .wt-tin .mono{overflow-wrap:anywhere;min-width:0}.win .sy-nm b,.win .sy-nm small{overflow-wrap:break-word}.win .wt-tin{flex-wrap:wrap}.win .wt-cv{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,45%) minmax(0,1fr)}.win .wt-cvh>*,.win .wt-cvx{flex-wrap:wrap;min-width:0;max-width:100%}.win .wt-cvht{flex:1 1 100%}.win .wt-cvht>*{overflow-wrap:anywhere}.win .sy-dev{grid-template-columns:minmax(0,1fr)}.win .sy-chm{grid-template-columns:34px minmax(0,1fr)}.win .sy-chm>span{min-width:0}.win .sy-chm>span:nth-child(n+3){grid-column:2}.win .sy-chips{flex-wrap:wrap}.win .sy-chip{white-space:normal}.win .sy-push{flex-wrap:wrap}.win .adc-b{grid-template-columns:minmax(0,1fr);grid-template-rows:minmax(0,35%) minmax(0,1fr)}.win .adc .sy-tr,.win .sy-tr{grid-template-columns:minmax(0,1fr)!important}.win .sy-upr{justify-content:flex-start}.win .wt-mr{grid-template-columns:32px minmax(0,1fr) auto}.win .wt-mn b{overflow-wrap:anywhere}.win .op-tr{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.win .op-tr>span{min-width:0;overflow-wrap:anywhere}.win .pj-pe>span{max-width:100%;overflow-wrap:anywhere}.win div:has(>div>h2.h1),.win div:has(>div>p.sub){flex-wrap:wrap}.win div:has(>h2.h1),.win div:has(>p.sub){min-width:min(100%,190px)}.win .pj-ftb{flex-wrap:wrap;flex:0 1 auto}.win div:has(>.pj-pv){grid-template-columns:minmax(0,1fr)!important;grid-template-rows:minmax(0,1fr) auto}.win .pj-pv{border:0;max-height:120px}.win .pj-ech{flex-wrap:wrap}.win .pj-ech>div{flex:1 1 100%}.win .pj-acr{grid-template-columns:minmax(0,1fr) auto}.win .sy-leg{flex-wrap:wrap}.win .sy-nm{min-width:min(100%,150px)}.win div:has(>.sy-nm){flex-wrap:wrap}.win .wt-mr>.wt-mt{grid-column:2/-1}.win .wt-mr>.pill{justify-self:start}.win .wt-ms,.win span:has(>.wt-ms){flex-wrap:wrap}.win .wt-ms{white-space:normal;max-width:100%;min-width:0;grid-column:2/-1}.win .wt-ms .pill{white-space:normal}.win .xwtn>b{font-size:11.5px}.win .wt-tin .mono{white-space:normal;flex:0 1 auto}.win .pj-fr{gap:4px;grid-template-columns:minmax(0,1fr) 56px 64px}.win .pj-fr>span{min-width:0;overflow:hidden;text-overflow:ellipsis}.win .wt-tl{overflow-x:auto}.win .wt-o{word-break:normal}.win .uc-evb{display:none}}@media (max-width:340px){#bar .l>img,#bar .bsep{display:none!important}}@media (max-width:480px){.win .sy-bar{flex-wrap:wrap}.win .sy-bar>.sy-search{flex:1 1 100%;min-width:0}.win #wgq{flex:1 1 100%;max-width:100%!important;min-width:0}#cbar .cb-row .sd-osc,#cbar .cb-row .cb-rec{font-size:0!important;gap:0;width:32px;min-width:32px;padding:0;justify-content:center;flex:none}#cbar .cb-row .sd-osc span,#cbar .cb-row .cb-rec span:not(:has(svg)):not([class*=dot]){font-size:0}#cbar .cb-spark{display:none}#cbar .cb-row input.cb-in{flex:1 1 0;min-width:110px}.win .adc-health{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));height:auto;gap:8px}.win .adc-hi{min-width:0;height:auto}.win .adc-hi>.sy-nm{min-width:0;overflow-wrap:anywhere}#bar .l,#bar .r{gap:0!important;min-width:0}#bar .r>*,#bar .tdw,#bar .nfw{flex:none}#bar .r>span.mono{display:none}#bar .r button{width:24px!important;min-width:24px!important;padding:0!important;justify-content:center;flex:none}#bar .wk-b{flex:none}.win div:has(>.en-tile){grid-template-columns:minmax(0,1fr)!important}.win .en-tile{min-width:0}.win .en-tile>*{overflow-wrap:anywhere}.win .en-cf,.win li:has(>.en-cst){flex-wrap:wrap}.win .en-cf>*,.win .en-cst{min-width:0;max-width:100%;overflow-wrap:anywhere;white-space:normal}.win div.pj-fs:has(>.pj-pv){grid-template-rows:minmax(0,96px) minmax(0,1fr) auto!important}.win .wt-bp:not(.shut){flex:0 1 212px;height:auto;overflow:hidden}.win .wb{height:auto;min-height:46px;padding-top:4px;padding-bottom:4px}.win .wb .tt{flex:1;min-width:0}.win .uc-nowl{display:none}.win .pj-acr>.pill{grid-column:1/-1;justify-self:start;display:inline-block;white-space:normal}.win .kb,.win .wsd{min-width:0;max-width:100%}.win .wsd .nc>div{flex-wrap:wrap}.win .pj-roots{min-height:0;max-height:120px;overflow:auto}.win .pj-root{flex:none}.win .en-kv{display:flex;flex-wrap:wrap;gap:8px 16px}.win .st-legend>span{display:block}.win .wz2{grid-template-columns:minmax(0,1fr)!important;grid-template-rows:minmax(0,28%) minmax(0,1fr)}.win .wz2-rail{border:0}.win .wt-vsm{grid-template-columns:40px minmax(0,1fr)!important;grid-template-rows:minmax(0,34%) minmax(0,1fr)}.win .wt-vsm>.wt-act{grid-row:1/-1}.win .wt-vsm>.wt-side{grid-column:2}.win .wt-vsm>.wt-ed{grid-column:2}.win .wt-vsm.noside>.wt-ed{grid-row:1/-1}.win .xwwg{grid-template-columns:minmax(0,1fr)!important}.win{max-height:calc(100vh - 223px)!important;min-height:0!important}.win .adc-web{flex-wrap:wrap;height:auto;min-height:30px;padding:4px 11px;white-space:normal;max-width:100%}.win .adc-web .mono{white-space:normal;overflow-wrap:anywhere;min-width:0}.win div:has(>.co-l){flex-wrap:wrap}.win .co-l{flex:1 1 180px}.win .co-d{overflow-wrap:anywhere}.win .tt{min-width:0;flex-wrap:wrap}.win .tt>small{white-space:normal;overflow-wrap:anywhere;min-width:0}.win .ag-tr,.win .ag-tr.ag-b{grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:6px 10px}.win .ag-tr>*{min-width:0;overflow-wrap:anywhere}.win .ag-tr .sy-chip,.win .ag-tr .pill{white-space:normal}.win .sy-grid{grid-template-columns:repeat(3,minmax(0,1fr))!important}.win .sy-grid>span{min-width:0;padding:6px 3px;overflow-wrap:anywhere;justify-content:center;text-align:center}.win .sy-grid>.sy-gh{letter-spacing:0;text-transform:none}.win .sy-grid>span:has(+*):first-child{justify-content:flex-start}.win .wz2-ft{flex-wrap:wrap;padding-left:14px;padding-right:14px}.win .wz2-ft button{min-width:0;white-space:normal;max-width:100%}.win .wz2-top{flex-wrap:wrap;padding-left:14px;padding-right:14px}.win .wt-bpt{flex-wrap:wrap;height:auto;min-height:33px}.win .xwtn>b{overflow-wrap:anywhere}.win .op-tr>span{font-size:12px}.win .op-tr{gap:8px;padding-left:8px;padding-right:8px}.win .pill.a{white-space:normal;max-width:100%}.win .fl-f{flex-wrap:wrap;row-gap:4px}.win .fl-f .fl-next{flex:1 1 100%}.win .fl-stats{flex-wrap:wrap;gap:6px 14px}}"
            # Arabic in the Workflows window: words read right to left in data spans, and a duration may be wider than 70px
            "html[dir=rtl] .win[data-id=flows] .mono{direction:rtl}html[dir=rtl] .wt-run{grid-template-columns:24px minmax(0,1fr) auto minmax(70px,max-content)}"
            "html[dir=rtl] .fl-f{flex-wrap:wrap}html[dir=rtl] .fl-f .mono{min-width:max-content}"
            # phones, Arabic: the Evolve routines table turns into stacked rows, and short tags keep their own width
            "@media (max-width:480px){html[dir=rtl] .win[data-id=evolve] table.tbl,html[dir=rtl] .win[data-id=evolve] .tbl tbody,html[dir=rtl] .win[data-id=evolve] .tbl tr,html[dir=rtl] .win[data-id=evolve] .tbl td{display:block;text-align:start}"
            "html[dir=rtl] .win[data-id=evolve] .tbl thead{display:none}html[dir=rtl] .win[data-id=evolve] .pill{flex:none;min-width:max-content}html[dir=rtl] .win[data-id=evolve] .row{flex-wrap:wrap}html[dir=rtl] .win[data-id=evolve] .row>.lbl{min-width:max-content}}"
            "@media (max-width:480px){.win .sg2{flex-wrap:wrap;max-width:100%}}html[dir=rtl] .win[data-id=deskagent] ol>li{unicode-bidi:plaintext}body:has(.win[data-id=setup]) #hmotto{visibility:hidden}body:has(.win[data-id=setup]) :is(#widgets,#cbar,#bellN,.au-end){display:none!important}@media (max-width:480px){.win .wz2-cards,.win .wz2-cards.c2,.win .wz2-g2,.win .wz2 .wz2-conns,.win .wz2 .wz2-apps,.win .wz2 .wz2-mc{grid-template-columns:minmax(0,1fr)!important}.win .wz2-b{padding-inline:6px}.win .wz2-card{padding:10px 8px;gap:8px}.win .wz2-ct{min-width:0;flex:1 1 0}.win .wz2-card .wz2-cico{width:26px;height:26px}.win .wz2-mt,.win .wz2-sr,.win .wz2-mr,.win .wz2 div:has(>.sy-sw),.win .wz2 div:has(>.btn),.win .wz2-ct b,.win .wz2 .wz2-row{flex-wrap:wrap;height:auto}.win .wz2-mt>*,.win .wz2 .pill{white-space:normal;min-width:0;max-width:100%}.win .wz2 div:has(>.sy-sw)>div,.win .wz2 div:has(>.btn)>div{min-width:140px}.win .wz2-gr,.win .wz2-sr,.win .wz2-dv,.win .wz2-dvr{display:flex;flex-wrap:wrap;height:auto;gap:4px 8px}.win .wz2-gr>span{min-width:0;max-width:100%;white-space:normal}.win .wz2-mr{grid-template-columns:28px minmax(0,1fr)!important;gap:8px;padding-inline:6px}.win .wz2-mfp{grid-column:2;align-items:flex-start}.win .wz2-mt>b{font-size:12px;overflow-wrap:anywhere;flex-wrap:wrap}}</style>"
            "<link rel=\"icon\" href=\"data:,\">").encode() + b"<script>" + _script("arabic_windows.js") + b"</script><script>" + _script("arabic_admin.js") + b"</script><script>" + _script("arabic_work.js") + b"</script><script>" + _script("arabic.js") + b"</script>"

# (old, new): every occurrence, so a string used as a translation key stays equal to its lookups.
FIXES = (
    # a toast never shows raw JSON or an object: only a sentence
    ("function toast(title,body,opts={}){ ", "function toast(title,body,opts={}){if(typeof body!=='string'||/^\\s*([\\[{<]|\"|undefined$|null$)/.test(body)) body='The service gave no readable reason.'; "),
    # a schedule suggestion is read back into the parser: give it the English words, not the Arabic on screen
    ("inp.value=b.textContent; show(); commit();", "inp.value=(b.firstChild&&b.firstChild.__en)||b.textContent; show(); commit(); inp.value=b.textContent;"),
    ("if(!document.getElementById('hm-figtree'))", "if(false)"),
    ("Figtree,Inter,sans-serif", "Inter,sans-serif"),
    ("'Figtree, Inter, sans-serif':'Inter, Figtree, sans-serif'", "'Inter, sans-serif':'Inter, sans-serif'"),
    ("Ambience, wind and world", "Ambience, wind, and world"),
    ("Skill, GEPA and loop", "Skill, GEPA, and loop"),
    ("App, GEPA and loop", "App, GEPA, and loop"),
    ("App, skills and harness", "App, skills, and harness"),
    # the store catalogue's upstream descriptions
    ("Self-hosted, secure and highly", "Self-hosted, secure, and highly"),
    ('local Whisper and Piper', 'local Whisper, and Piper'),
    ('whiteboards and databases', 'whiteboards, and databases'),
    ('skills and scheduling', 'skills, and scheduling'),
    ('Expenses and Tasks', 'Expenses, and Tasks'),
    ('Flutter and React', 'Flutter, and React'),
    ('Document and Analyze', 'Document, and Analyze'),
    ('queues and scheduled tasks', 'queues, and scheduled tasks'),
    ('open source and self-hosted', 'open source, and self-hosted'),
    ('mangas, BDs, magazines and eBooks', 'mangas, BDs, magazines, and eBooks'),
    ('support and sales', 'support, and sales'),
    ('fast and ready', 'fast, and ready'),
    ('notes and images', 'notes, and images'),
    ('quick and anonymous', 'quick, and anonymous'),
    ('STUN and the', 'STUN, and the'),
    ('weather and astronomy', 'weather, and astronomy'),
    ('easy and free', 'easy, and free'),
    ('accounting and tax', 'accounting, and tax'),
    ('fast and reliable chat', 'fast, and reliable chat'),
    ('easy to use and deploy', 'easy to use, and deploy'),
    ('Collections and Playlists', 'Collections, and Playlists'),
)
OUTSIDE = re.compile(rb"<link\b[^>]*https://fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*")

# Every place a weight is written: CSS, the font shorthand, an SVG attribute, a canvas font string.
WEIGHT = re.compile(rb"""(font-weight\s*(?::|=["'])\s*|\bfont\s*:\s*(?:italic\s+)?|\.font\s*=\s*[`'"](?:italic\s+)?)"""
                    rb"""([1-9]00|normal|bolder|bold|lighter)\b(?!\.)""")

def _clamp(m):
    """A style rule rewritten in the served bytes holds for elements that appear only mid-animation too."""
    old = m[2]
    return m[1] + (b"600" if old in (b"600", b"700", b"800", b"900", b"bold", b"bolder") else b"500")

def brand(html):
    html, n = OUTSIDE.subn(b"", html)
    if not n:
        raise RuntimeError("brand: the outside font links were not found")
    for old, new in FIXES:
        if old.encode() not in html:
            raise RuntimeError("brand: text to fix was not found: " + old)
        html = html.replace(old.encode(), new.encode())
    html = WEIGHT.sub(_clamp, html)
    head, mark, tail = html.partition(b"</head>")
    if not mark:
        raise RuntimeError("brand: no </head>")
    return head + style() + mark + tail

def font(path):
    """(bytes, content type) for /fonts/<name>, or None. The name is looked up, never joined from the request."""
    name = path[len("/fonts/"):] if path.startswith("/fonts/") else ""
    if name not in TYPES:
        return None
    with open(os.path.join(FONTS, name), "rb") as f:
        return f.read(), TYPES[name]
