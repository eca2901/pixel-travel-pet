#!/usr/bin/env python3
"""Pixel travel pet helper. Three jobs, all run the pet page in a headless browser.

  preflight                                       must print PREFLIGHT OK before starting; also prints EXTRA open-meteo reachable|not-confirmed
  looks    <page.html> <out.png>                  Bobo's own #looks sheet as one PNG
  sketches <page.html> <sketches.js> <out.png>    3 character ideas side by side
  scenes   <page.html> "Home,City1,City2" <out.png>  big day/night view of each scene + detail scores
  foods    <page.html> <out.png>                  big view of each food: eating (start, half way) + menu icon
  icons    <page.html> <out_dir>                  home screen icons from the current character
  check    <page.html> --tz Area/City --home HomeScene [--old "Taipei,MRT,..."]
                                                  error + completeness check

sketches.js must set window.SKETCHES = [{name:'Momo', draw:function(Q,cx,base,o,fr){...}}]
where draw has the exact hdBobo contract (see references/character.md).
"""
import sys, os, re, json, argparse, datetime, glob, shutil
from zoneinfo import ZoneInfo

def browser():
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("NO_BROWSER: playwright is not installed. Try: pip install playwright && playwright install chromium. "
                 "Run: python3 scripts/render.py preflight")
    return sync_playwright

BROWSER_TRIED = []
def browser_candidates():
    """Browsers to try, in order: one you name (PET_BROWSER: a program path, a ws:// or http:// address of a
    running Chrome, or none for no-browser mode), then Playwright's own, then Chrome or Chromium on this computer. A launcher whose real program
    is missing (a broken symlink) is skipped."""
    out, seen = [], set()
    env = os.environ.get('PET_BROWSER', '').strip()
    if env.lower() == 'none': return []  # no-browser mode on purpose
    if env: out.append(('cdp', env) if env.startswith(('ws://', 'wss://', 'http://', 'https://')) else ('exe', env))
    out.append(('playwright', None))
    for c in [shutil.which('google-chrome'), shutil.which('google-chrome-stable'), shutil.which('chromium'),
              shutil.which('chromium-browser'), '/usr/bin/google-chrome', '/usr/bin/chromium',
              '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome']:
        if c and os.path.exists(c) and os.path.realpath(c) not in seen:
            seen.add(os.path.realpath(c)); out.append(('exe', c))
    return out

_WORKS = []
def launch(p):
    """Start the first browser that really opens a page; remember it for the rest of this run."""
    order = _WORKS + [c for c in browser_candidates() if c not in _WORKS]
    for kind, val in order:
        try:
            if kind == 'cdp': b = p.chromium.connect_over_cdp(val)
            elif kind == 'exe': b = p.chromium.launch(executable_path=val)
            else: b = p.chromium.launch()
            b.new_page().close()
            if (kind, val) not in _WORKS: _WORKS[:] = [(kind, val)]
            return b
        except Exception as e:
            msg = (str(e).strip().splitlines() or ['failed'])[0][:160]
            BROWSER_TRIED.append('%s %s: %s' % (kind, val or '', msg))
    raise RuntimeError('no browser opened a page. Tried: ' + ' | '.join(BROWSER_TRIED[-6:]))

def chrome_path():  # kept for older callers
    return None

MOCK = """window.claude={use:async()=>null};(function(){const real=Date.now.bind(Date);
const off=%s;Date.now=()=>real()+off;})();"""

MOVE_MOCK = """window.claude={use:async()=>null};(function(){const real=Date.now.bind(Date);
window.__OFF=%s;Date.now=()=>real()+window.__OFF;})();"""

def open_page(p, html, at_ms=None, width=820):
    b = launch(p)
    pg = b.new_page(viewport={'width': width, 'height': 900})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.on('console', lambda m: errs.append('console: ' + m.text) if m.type == 'error' and 'ERR_' not in m.text else None)
    off = 'Date.parse("%s")-real()' % at_ms if at_ms else '0'
    pg.add_init_script(MOCK % off); real_font(pg)
    return b, pg, errs

FONT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'fonts', 'silkscreen-400.woff2')
def real_font(t):
    # serve the bundled Silkscreen (OFL) instead of Google Fonts, so text is measured in the real font
    css = "@font-face{font-family:'Silkscreen';src:url(https://fonts.gstatic.com/silkscreen.woff2) format('woff2')}"
    t.route('https://fonts.googleapis.com/**', lambda r: r.fulfill(status=200, content_type='text/css', body=css))
    t.route('https://fonts.gstatic.com/**', lambda r: r.fulfill(status=200, content_type='font/woff2', body=open(FONT, 'rb').read()))

def url(html, hash_=''):
    return 'file://' + os.path.abspath(html) + hash_


SKILL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REQUIRED = ['SKILL.md', 'assets/base/index.html', 'assets/base/manifest.json', 'assets/base/apple-touch-icon.png',
            'assets/base/icon-192.png', 'assets/base/icon-512.png', 'assets/reference/bobo-looks.png',
            'assets/reference/bobo-scenes.png', 'assets/reference/bobo-sketch-example.png',
            'references/code-map.md', 'references/character.md', 'references/style.md', 'references/backgrounds.md',
            'references/versions.md', 'references/weather.md', 'references/extras.md', 'references/welcome.md', 'references/foods.md', 'assets/reference/bobo-foods.png', 'assets/fonts/silkscreen-400.woff2']

OPEN_METEO_PROBE = 'https://api.open-meteo.com/v1/forecast?latitude=38.72&longitude=-9.14&daily=weather_code&forecast_days=1&timezone=auto'

def cmd_preflight(a):
    import subprocess
    # 1. skill files
    missing = [f for f in REQUIRED if not os.path.exists(os.path.join(SKILL_DIR, f))]
    base = os.path.join(SKILL_DIR, 'assets/base/index.html')
    if not missing and 'window.BOBO=' not in open(base, encoding='utf-8').read():
        missing.append('assets/base/index.html (damaged)')
    if missing:
        print('PREFLIGHT STOP skill_files: missing ' + ', '.join(missing)); sys.exit(2)
    # 2. Pillow (pictures) and Node.js (trip-plan export, no-browser pictures)
    try: import PIL; pil = True
    except ImportError:
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', 'pillow'], capture_output=True)
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'pillow'], capture_output=True)
        try: import PIL; pil = True
        except ImportError: pil = False
    node = shutil.which('node')
    if not pil: print('PREFLIGHT STOP pillow: Python imaging is missing and could not be installed. Try: pip install pillow'); sys.exit(4)
    if not node: print('PREFLIGHT WARN node: Node.js not found. Trip-plan export and no-browser pictures need it.')
    # 3. hidden browser (one install attempt)
    def try_browser():
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            return 'playwright not installed'
        try:
            with sync_playwright() as p:
                b = launch(p)
                pg = b.new_page(); errs = []
                pg.on('pageerror', lambda e: errs.append(str(e)))
                pg.add_init_script(MOCK % '0')
                pg.goto(url(base, '#looks')); pg.wait_for_timeout(1500)
                n = pg.evaluate('document.querySelectorAll("canvas").length'); b.close()
                if errs: return 'page error: ' + errs[0]
                if n < 20: return 'look book did not draw'
                return None
        except Exception as e:
            return str(e).splitlines()[0]
    err = try_browser()
    if err and os.environ.get('PET_BROWSER', '').strip().lower() != 'none':
        steps = [('pip install playwright', [sys.executable, '-m', 'pip', 'install', '-q', 'playwright']),
                 ('pip install playwright (system)', [sys.executable, '-m', 'pip', 'install', '-q', '--break-system-packages', 'playwright']),
                 ('playwright install chromium', [sys.executable, '-m', 'playwright', 'install', 'chromium'])]
        if os.environ.get('BOBO_INSTALL_DEPS') == '1': steps.append(('playwright install-deps', [sys.executable, '-m', 'playwright', 'install-deps', 'chromium']))
        for name, cmd in steps:
            try: r = subprocess.run(cmd, capture_output=True, text=True, timeout=600); ok = r.returncode == 0; tail = (r.stderr or r.stdout).strip().splitlines()[-1:] if not ok else []
            except Exception as e: ok, tail = False, [str(e)]
            print('PREFLIGHT repair %s: %s' % (name, 'ok' if ok else 'failed ' + (tail[0][:120] if tail else '')))
        err = try_browser()
    if err:
        print('PREFLIGHT NO-BROWSER: ' + err)
        print('PREFLIGHT tried: ' + (' | '.join(BROWSER_TRIED[-6:]) or 'nothing'))
        print('PREFLIGHT To use a browser that works here, set PET_BROWSER to its program path or to a running Chrome\'s ws:// address.')
        if not getattr(a, 'allow_no_browser', False) or not node:
            if not node: print('PREFLIGHT STOP browser: no browser and no Node.js, so pictures cannot be drawn.')
            sys.exit(3)
        print('PREFLIGHT OK no-browser mode: pictures are drawn with Node and Pillow; check runs the tests it can and lists what it skipped'); return
    print('PREFLIGHT OK (code runs, skill files complete, hidden browser draws the pet)')
    # Extra, never blocks: can this chat reach Open-Meteo? (decides weather for file pets, SKILL.md Step 0)
    import urllib.request
    probe = OPEN_METEO_PROBE
    try:
        with urllib.request.urlopen(probe, timeout=8) as r:
            ok = r.status == 200 and b'"daily"' in r.read(4000)
    except Exception:
        ok = False
    print('EXTRA open-meteo ' + ('reachable' if ok else 'not-confirmed') + ' ' + probe)

ONLY_JS = r"""(terms=>{const box=document.querySelector('body > div:last-of-type');
  box.querySelectorAll('figure').forEach(f=>{const h=f.parentElement&&f.parentElement.previousElementSibling,c=((f.textContent||'')+' '+(h&&h.tagName==='H3'?h.textContent:'')).toLowerCase();if(!terms.some(t=>c.includes(t)))f.remove()});
  box.querySelectorAll('h3').forEach(h=>{const g=h.nextElementSibling;if(g&&!g.querySelector('figure')){g.remove();h.remove()}})})"""

REF = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets', 'reference')

def finish(out, label, ref=None, use_ref=True, page_h=1600):
    """Print the image path(s). Tall images are also split into pages so details stay readable.
    With a Bobo reference, a side-by-side copy is written next to it (*-vs-bobo.png): look at that one."""
    from PIL import Image, ImageDraw
    paths = [out]
    if ref and use_ref and os.path.exists(os.path.join(REF, ref)):
        new, old = Image.open(out).convert('RGB'), Image.open(os.path.join(REF, ref)).convert('RGB')
        W = 800; sc = lambda im: im.resize((W, round(im.height * W / im.width)))
        new, old = sc(new), sc(old); H = max(new.height, old.height) + 34
        both = Image.new('RGB', (W * 2 + 20, H), '#ffffff'); d = ImageDraw.Draw(both)
        d.text((8, 8), 'NEW', fill='#222'); d.text((W + 28, 8), 'BOBO (reference): match its detail, outlines and colour count', fill='#222')
        both.paste(new, (0, 34)); both.paste(old, (W + 20, 34))
        out = out[:-4] + '-vs-bobo.png'; both.save(out); paths = [out]
    im = Image.open(out)
    if im.height > page_h * 1.15:
        paths = []
        n = -(-im.height // page_h); ph = -(-im.height // n)
        for i in range(n):
            pp = '%s-p%d.png' % (out[:-4], i + 1); im.crop((0, max(0, i * ph - 40), im.width, min(im.height, (i + 1) * ph))).save(pp); paths.append(pp)
    for x in paths: print(label, x)

def only(pg, a):
    terms = [t.strip().lower() for t in (getattr(a, 'only', '') or '').split(',') if t.strip()]
    if terms: pg.evaluate(ONLY_JS + '(' + json.dumps(terms) + ')'); pg.wait_for_timeout(100)

# ---------- No-browser mode: the pixel art drawn with Node and Pillow (approval pictures only) ----------
_HAS_BROWSER = []
def has_browser():
    """True when a browser opens a page here. Without one, pictures are drawn with Node and Pillow instead."""
    if _HAS_BROWSER: return _HAS_BROWSER[0]
    ok = False
    if os.environ.get('PET_BROWSER', '').strip().lower() != 'none':
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p: launch(p).close(); ok = True
        except Exception: ok = False
    _HAS_BROWSER.append(ok)
    if not ok: print('NOTE no browser here: drawing the pictures with Node and Pillow instead')
    return ok

def pet_drawing_src(page):
    """The pet's drawing code only (hd* functions, HD_* colours, SOUV, FOODS), without the app around it."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import apply as AP
    html = open(page, encoding='utf-8').read()
    names = list(dict.fromkeys(re.findall(r'\bfunction (hd\w+)\s*\(', html)))
    consts = list(dict.fromkeys(re.findall(r'\bconst (HD_\w+|SOUV|FOODS|DRINK_VIA_STRAW)\b', html)))
    parts, seen = [], set()
    where = {}
    def grab(name, front=False):
        if name in seen:
            if front and name in where:  # needed earlier: move it to the front
                t = where[name]; parts.remove(t); parts.insert(0, t)
            return True
        for f in (AP.span_function, AP.span_const):
            r = f(html, name)
            if r and not r[1]:
                t = html[r[0][0]:r[0][1]]; seen.add(name); where[name] = t
                parts.insert(0, t) if front else parts.append(t); return True
        return False
    for n in consts + names: grab(n)
    return html, parts, grab

def run_pixels(page, jobs, pre=''):
    """Run drawing jobs in Node; any helper a job needs is pulled in from the pet automatically."""
    import subprocess
    html, parts, grab = pet_drawing_src(page)
    for _ in range(25):
        payload = json.dumps({'src': '\n'.join(parts), 'pre': pre, 'jobs': jobs})
        r = subprocess.run(['node', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pixels.cjs')],
                           input=payload, capture_output=True, text=True, timeout=120)
        try: res = json.loads(r.stdout)
        except Exception: sys.exit('FAIL no-browser drawing: ' + (r.stderr.strip().splitlines() or ['node failed'])[-1])
        errs = [res['fatal']] if isinstance(res, dict) else [x.get('error') for x in res if x.get('error')]
        missing = [m.group(1) for e in errs for m in [re.search(r'(\w+) is not defined', e or '')] if m]
        early = [m.group(1) for e in errs for m in [re.search(r"access '(\w+)' before initialization", e or '')] if m]
        if missing and all(grab(n, front=True) for n in set(missing)): continue
        if early and all(grab(n, front=True) for n in set(early)): continue
        if isinstance(res, dict): sys.exit('FAIL no-browser drawing: ' + res['fatal'])
        return res
    return res

def replay(rects, w=128, h=92, scale=4, bg='#f3ead8'):
    from PIL import Image, ImageColor
    im = Image.new('RGBA', (w, h), bg)
    for x, y, rw, rh, col, al in rects:
        try: c = ImageColor.getrgb(col)
        except Exception: continue
        x0, y0, x1, y1 = max(0, int(x)), max(0, int(y)), min(w, int(x + rw)), min(h, int(y + rh))
        if x1 <= x0 or y1 <= y0: continue
        a = max(0, min(1, float(al)))
        if len(c) == 4: a *= c[3] / 255
        layer = Image.new('RGBA', (x1 - x0, y1 - y0), c[:3] + (round(255 * a),))
        im.alpha_composite(layer, (x0, y0))
    return im.convert('RGB').resize((w * scale, h * scale), Image.NEAREST)

def nb_sheet(sections, out, cols=3):
    """sections: [(title, [(caption, image), ...])] -> one tall PNG with headings."""
    from PIL import Image, ImageDraw, ImageFont
    try: f1, f2 = ImageFont.load_default(size=30), ImageFont.load_default(size=20)
    except TypeError: f1 = f2 = ImageFont.load_default()
    tw, th = sections[0][1][0][1].size; gap = 14; W = cols * tw + (cols + 1) * gap
    H = gap
    for t, tiles in sections: H += 44 + ((len(tiles) + cols - 1) // cols) * (th + 30 + gap)
    o = Image.new('RGB', (W, H), '#f6f3ea'); d = ImageDraw.Draw(o); y = gap
    for t, tiles in sections:
        d.text((gap, y + 4), t, fill='#2b1a10', font=f1); y += 44
        for i, (cap, im) in enumerate(tiles):
            x = gap + (i % cols) * (tw + gap); yy = y + (i // cols) * (th + 30 + gap)
            o.paste(im, (x, yy)); d.text((x + 2, yy + th + 4), cap[:48], fill='#222', font=f2)
        y += ((len(tiles) + cols - 1) // cols) * (th + 30 + gap)
    o.save(out)

SK_TILES = [('Happy', 10, "{face:'happy',blush:true}", ''), ('Eating', 10, "{face:'happy'}", "hdAnim(q,'coffee',3,48,82);"),
            ('Rainy day', 11, "{fit:{umbrella:true}}", ''), ('Sleepy night', 21, "{face:'sleep'}", ''),
            ('Smallest (stage 0)', 10, "{stage:0,face:'happy'}", ''), ('Biggest (stage 3) + crown', 10, "{stage:3,face:'happy',crown:true}", '')]

def nb_sketches(a):
    js = open(a.js).read()
    names = re.findall(r"name\s*:\s*['\"]([^'\"]+)", js)
    jobs = []
    for i in range(len(names)):
        for lab, hr, o, extra in SK_TILES:
            jobs.append({'code': "const s=window.SKETCHES[%d],real=hdBobo;hdBobo=s.draw;const night=hdSky(q,%d,false,0);hdScene(q,'plain',night,.5);hdGround(q,night,'plain');"
                                 "s.draw(q,48,82,Object.assign({stage:1,face:'ok',pearl:-1,scene:'plain'},%s),0);%shdBobo=real;" % (i, hr, o, extra)})
    res = run_pixels(a.page, jobs, js); k = 0; secs = []
    for n in names:
        tiles = []
        for lab, *_ in SK_TILES:
            r = res[k]; k += 1
            if r.get('error'): print('ERROR sketch %s %s: %s' % (n, lab, r['error']))
            tiles.append((lab, replay(r['rects'])))
        secs.append((n, tiles))
    nb_sheet(secs, a.out); finish(a.out, 'SKETCH_PNG', 'bobo-sketch-example.png', not a.no_ref)

def nb_scenes(a):
    names = [n.strip() for n in a.names.split(',') if n.strip()]
    jobs = [{'code': "const night=hdSky(q,%d,false,0);hdScene(q,%s,night,.5);hdGround(q,night,%s);hdBobo(q,48,82,{stage:1,face:'ok',pearl:-1,scene:%s},0);" % (hr, json.dumps(n), json.dumps(n), json.dumps(n))}
            for n in names for hr in (10, 21)]
    res = run_pixels(a.page, jobs); secs = []
    for i, n in enumerate(names):
        tiles = []
        for j, lab in enumerate(('Day', 'Night')):
            r = res[i * 2 + j]
            if r.get('error'): print('ERROR scene %s %s: %s' % (n, lab, r['error']))
            tiles.append((lab, replay(r['rects'])))
        secs.append((n, tiles))
    nb_sheet(secs, a.out, cols=2); finish(a.out, 'SCENES_PNG', 'bobo-scenes.png', not a.no_ref)

def nb_foods(a):
    probe = run_pixels(a.page, [{'code': "q(0,0,1,1,JSON.stringify(FOODS.filter(f=>f.k).map(f=>[f.id,f.n])),1);"}])[0]['rects']
    foods = json.loads(probe[0][4]) if probe else []
    props = {'coffee': 'coffee', 'boba': 'boba', 'xlb': 'steamer', 'noodles': 'noodles', 'sweet': 'cake'}
    jobs = []
    for fid, n in foods:
        for code in ("hdAnim(z,%s,1,14,27);", "hdAnim(z,%s,14,14,27);", "hdProp(z,%s,28,27,0);"):
            arg = json.dumps(props.get(fid, fid)) if 'hdProp' in code else json.dumps(fid)
            jobs.append({'code': "const z=(a,b,w,h,c,al)=>q(a*2-20,b*2+4,w*2,h*2,c,al);" + code % arg})
    res = run_pixels(a.page, jobs); secs = []; k = 0
    for fid, n in foods:
        tiles = []
        for lab in ('Eating: first bite', 'Eating: half way', 'Feed menu icon'):
            r = res[k]; k += 1
            if r.get('error'): print('ERROR food %s %s: %s' % (n, lab, r['error']))
            tiles.append((lab, replay(r['rects'], 80, 64, 5)))
        secs.append((n, tiles))
    nb_sheet(secs, a.out); finish(a.out, 'FOODS_PNG', 'bobo-foods.png', not a.no_ref)

def nb_looks(a):
    """A look book without a browser: every scene by day and night, moods, outfits, foods and souvenirs."""
    html = open(a.page, encoding='utf-8').read()
    m = re.search(r'function hdScene\b[\s\S]*?\n}\n', html)
    scenes = list(dict.fromkeys(re.findall(r'name\s*===\s*["\']([^"\']+)', m.group(0) if m else '')))
    faces = list(dict.fromkeys(re.findall(r'face\s*===\s*["\'](\w+)', html))) or ['happy', 'ok', 'sad', 'sleep']
    fits = list(dict.fromkeys(re.findall(r'fit\.(\w+)', html)))[:12]
    probe = run_pixels(a.page, [{'code': "q(0,0,1,1,JSON.stringify(Object.keys(SOUV)),1);"}])[0]['rects']
    souv = json.loads(probe[0][4]) if probe else []
    only = [w.strip().lower() for w in (a.only or '').split(',') if w.strip()]
    keep = lambda t: not only or any(w in t.lower() for w in only)
    groups = [('Scenes', [('%s %s' % (n, 'at night' if hr == 21 else 'by day'), "const night=hdSky(q,%d,false,0);hdScene(q,%s,night,.5);hdGround(q,night,%s);hdBobo(q,48,82,{stage:1,face:'ok',pearl:-1,scene:%s},0);" % (hr, json.dumps(n), json.dumps(n), json.dumps(n))) for n in scenes for hr in (10, 21)]
              + ([('Countdown week', "const h=wxCity({zone:'SYD'}),night=hdSky(q,10,false,0);hdScene(q,h,night,.5);hdGround(q,night,h);hdBobo(q,48,82,{stage:1,face:'ok',pearl:-1,scene:h},0);hdPacked(q);")] if 'function hdPacked' in html else [])),
              ('Moods', [(f, "const night=hdSky(q,%d,false,0);hdScene(q,'plain',night,.5);hdGround(q,night,'plain');hdBobo(q,48,82,{stage:1,face:%s,pearl:-1,scene:'plain'},0);" % (21 if f == 'sleep' else 10, json.dumps(f))) for f in faces]),
              ('Outfits', [(f, "const night=hdSky(q,10,false,0);hdScene(q,'plain',night,.5);hdGround(q,night,'plain');hdBobo(q,48,82,{stage:1,face:'happy',pearl:-1,scene:'plain',fit:{%s:true}},0);" % f) for f in fits]),
              ('Souvenirs', [(k, "q(0,0,128,92,'#f3ead8');hdSouv(q,%s,48,30,4);" % json.dumps(k)) for k in souv])]
    if 'function ppSpread' in html: groups.append(('Passport', [('Passport page: 4 stamps', "const d=DAYS[Math.min(1,DAYS.length-1)];ppSpread(q,d.date,d.items.slice(0,4).map((x,i)=>d.date+'_'+i),null,{c:1,b:1,x:1});")]))
    secs = []
    for title, items in groups:
        items = [(c, code) for c, code in items if keep(c) or keep(title)]
        if not items: continue
        res = run_pixels(a.page, [{'code': code} for _, code in items])
        tiles = []
        for (c, _), r in zip(items, res):
            if r.get('error'): print('ERROR looks %s: %s' % (c, r['error']))
            tiles.append((c, replay(r['rects'])))
        secs.append((title, tiles))
    nb_sheet(secs, a.out); finish(a.out, 'LOOKS_PNG')

def cmd_looks(a):
    if not has_browser(): return nb_looks(a)
    with browser()() as p:
        b, pg, errs = open_page(p, a.page)
        pg.goto(url(a.page, '#looks')); pg.wait_for_timeout(2500); only(pg, a)
        pg.locator('body > div').last.screenshot(path=a.out); b.close()
    finish(a.out, 'LOOKS_PNG'); [print('ERROR', e) for e in errs]

SKETCH_JS = r"""
(()=>{document.querySelectorAll('body > *:not(script)').forEach(e=>e.style.display='none');
const box=document.createElement('div');box.style.cssText='position:absolute;left:0;top:0;width:100%;box-sizing:border-box;font:14px system-ui;padding:12px;background:#f6f3ea;color:#222';document.body.appendChild(box);
const real=window.hdBobo;
const tile=(g,label,scene,hr,o,draw,extra)=>{const c=document.createElement('canvas');c.width=128;c.height=92;c.style.cssText='width:100%;image-rendering:pixelated;border-radius:6px';const cx=c.getContext('2d');
  const q=(a,b,w,h,col,al)=>{if(w<=0||h<=0)return;cx.globalAlpha=al==null?1:al;cx.fillStyle=col;cx.fillRect(a,b,w,h);cx.globalAlpha=1};
  const night=hdSky(q,hr,false,0);hdScene(q,scene,night,.5);hdGround(q,night,scene);window.hdBobo=draw;
  try{draw(q,48,82,{stage:1,face:'ok',pearl:-1,scene,...o},0);if(extra)extra(q)}catch(e){console.error('sketch '+label+': '+e)}window.hdBobo=real;
  const f=document.createElement('figure');f.style.margin='0';const cap=document.createElement('figcaption');cap.textContent=label;cap.style.padding='3px 2px';f.append(c,cap);g.appendChild(f)};
(window.SKETCHES||[]).forEach((s,i)=>{const h=document.createElement('h3');h.textContent=(i+1)+'. '+s.name;h.style.margin='14px 0 6px';box.appendChild(h);
  const g=document.createElement('div');g.style.cssText='display:grid;grid-template-columns:repeat(4,1fr);gap:8px';box.appendChild(g);
  tile(g,'Happy','plain',10,{face:'happy',blush:true},s.draw);
  tile(g,'Eating','plain',10,{face:'happy'},s.draw,q=>hdAnim(q,'coffee',3,48,82));
  tile(g,'Rainy day','plain',11,{fit:{umbrella:true}},s.draw);
  tile(g,'Sleepy night','plain',21,{face:'sleep'},s.draw);
  tile(g,'Smallest (stage 0)','plain',10,{stage:0,face:'happy'},s.draw);
  tile(g,'Biggest (stage 3) + crown','plain',10,{stage:3,face:'happy',crown:true},s.draw)});})();
"""

def cmd_sketches(a):
    if not has_browser(): return nb_sketches(a)
    js = open(a.js).read()
    with browser()() as p:
        b, pg, errs = open_page(p, a.page, width=1600)  # 3 tiles a row at about 4x, so details show
        pg.goto(url(a.page)); pg.wait_for_timeout(1200)
        pg.add_script_tag(content=js); pg.add_script_tag(content=SKETCH_JS); pg.wait_for_timeout(300)
        pg.locator('body > div').last.screenshot(path=a.out); b.close()
    finish(a.out, 'SKETCH_PNG', 'bobo-sketch-example.png', not a.no_ref); [print('ERROR', e) for e in errs]

METRIC_JS = r"""
const __shot=(name,h,withScene)=>{const c=document.createElement('canvas');c.width=128;c.height=92;const g=c.getContext('2d');
 const q=(a,b,w,hh,col,al)=>{if(w<=0||hh<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,hh);g.globalAlpha=1};
 const night=hdSky(q,h,false,0);if(withScene)hdScene(q,name,night,.5);return {c,d:g.getImageData(0,0,128,92).data}};
window.__sceneMetrics=(name)=>{const out={};[10,21].forEach(h=>{const a=__shot(name,h,true).d,b=__shot(name,h,false).d;let diff=0,glow=0;const cols=new Set();
 for(let i=0;i<a.length;i+=4){if(a[i]===b[i]&&a[i+1]===b[i+1]&&a[i+2]===b[i+2])continue;diff++;cols.add(a[i]+','+a[i+1]+','+a[i+2]);if(a[i]>220&&a[i+1]>170&&a[i+2]<190)glow++}
 out[h===10?'day':'night']={cover:Math.round(diff/117.76),colours:cols.size,glow}});return out};
"""

# 82: a ride (boat, camel) is drawn before the pet, which sits on it. Every scene, every stage: the pet's box must look
# the same when the pet is drawn again on top (works with a canvas and in Node)
RIDE_JS = r"""
window.__rides=()=>{const src=hdScene.toString(),names=[...new Set([...src.matchAll(/name\s*===\s*["']([^"']+)/g)].map(m=>m[1]))].filter(n=>n!=='Business'),bad=[];
 if(typeof hdRide==='function'&&!/hdRide\(/.test(hdBobo.toString()))bad.push("hdBobo doesn't call hdRide, so a ride can cover the pet. Fix: keep hdBobo's first line from the base");
 names.forEach(sc=>{for(let s=3;s>=0;s--){const px=[],q=(x,y,w,h,c,a)=>{for(let j=Math.max(0,Math.round(y));j<Math.min(92,Math.round(y+h));j++)for(let i=Math.max(0,Math.round(x));i<Math.min(128,Math.round(x+w));i++)px[j*128+i]=c+'/'+(a==null?1:a)};
  const o={stage:s,face:'happy',pearl:-1,scene:sc},r=hdBobo(q,48,82,o,0),A=px.slice();hdBobo(q,48,r.top+r.h,{...o,scene:'plain',ride:false},0);let d=0;
  for(let y=Math.max(0,r.top-18);y<Math.min(92,r.top+r.h);y++)for(let x=r.left;x<r.left+r.w;x++)if(A[y*128+x]!==px[y*128+x])d++;
  if(d){bad.push('Scene "'+sc+'": something is drawn over the pet at stage '+s+' ('+d+' px hidden). Fix: draw a ride first in hdRide() and return how far to lift the pet onto it (code-map.md §3)');break}}});
 return{bad,n:names.length}};
"""

FOODS_JS = r"""
(()=>{document.querySelectorAll('body > *:not(script)').forEach(e=>e.style.display='none');const B=window.BOBO;
const box=document.createElement('div');box.style.cssText='position:absolute;left:0;top:0;width:1000px;box-sizing:border-box;font:14px system-ui;padding:12px;background:#f6f3ea;color:#222';document.body.appendChild(box);
const props={coffee:'coffee',boba:'boba',xlb:'steamer',noodles:'noodles',sweet:'cake'};
const mk=(row,label,fn)=>{const f=document.createElement('figure');f.style.margin='0';const c=document.createElement('canvas');c.width=80;c.height=64;c.style.cssText='width:100%;image-rendering:pixelated;border-radius:6px';const g=c.getContext('2d');
  const q=(a,b,w,h,col,al)=>{if(w<=0||h<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,h);g.globalAlpha=1};q(0,0,80,64,'#f3ead8');q(0,58,80,6,'#e6dcc6');
  try{fn((a,b,w,h,col,al)=>q(a*2-20,b*2+4,w*2,h*2,col,al))}catch(e){console.error(label+': '+e)}
  const cap=document.createElement('figcaption');cap.textContent=label;f.append(c,cap);row.appendChild(f)};
B.FOODS.filter(f=>f.k).forEach(f=>{const h=document.createElement('h3');h.textContent=f.n+'  ·  '+f.zh;h.style.margin='12px 0 4px';box.appendChild(h);
 const row=document.createElement('div');row.style.cssText='display:grid;grid-template-columns:repeat(3,1fr);gap:10px';box.appendChild(row);
 mk(row,'Eating: first bite',z=>hdAnim(z,f.id,1,14,27));
 mk(row,'Eating: half way',z=>hdAnim(z,f.id,14,14,27));
 mk(row,'Feed menu icon',z=>hdProp(z,props[f.id],28,27,0))})})();
"""

ICON_JS = r"""
(()=>{const c=document.createElement('canvas');c.width=64;c.height=64;const g=c.getContext('2d');
 const q=(a,b,w,h,col,al)=>{if(w<=0||h<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,h);g.globalAlpha=1};
 q(0,0,64,64,'#2f7d6d');q(0,48,64,16,'#5fae4a');q(0,48,64,1,'#9be26a');[[8,8],[46,6],[52,12],[14,18]].forEach(([a,b],i)=>q(a,b,i?2:4,i?2:4,i?'#fff4b0':'#ffd34a'));
 hdBobo(q,32,58,{stage:0,face:'happy',pearl:-1,blush:true},0);window.__ICON=c.toDataURL()})();
"""

CHECK_JS = r"""
(()=>{const out={fail:[],warn:[]};if(!window.BOBO)return{fail:['Missing the line window.BOBO={INTRO,DAYS,HOTEL,SOUV,FOODS,TODOS,PHR,GAMES,EXTRAS,FLIGHT:{FLY_AT,LAND_AT,HOME_AT}}; at the end of the script'],warn:[],dates:[]};const {DAYS,HOTEL,SOUV,FOODS}=window.BOBO;
 const dates=DAYS.map(d=>d.date),cities=[...new Set(DAYS.map(d=>d.city))];
 dates.forEach(d=>{if(!SOUV[d])out.fail.push('No souvenir for '+d)});
 const IN=window.BOBO.INTRO,nm=((document.getElementById('nm')||{}).textContent||document.title).split(/[·|]/)[0].trim().split(' ')[0];if(!Array.isArray(IN)||!IN.length)out.fail.push('INTRO missing. Fix: const INTRO=[up to 3 short pages: what '+nm+' is, the trip, what you can do], and INTRO in window.BOBO');else{const pp=IN.map(x=>pages(x)),np=pp.flat().length;if(np>3)out.fail.push('INTRO is '+np+' pages. Fix: keep it to 3'+pp.map((x,i)=>x.length>1?' ("'+IN[i].slice(0,30)+'…" takes '+x.length+')':'').join(''));if(nm!=='Bobo'&&/Bobo|Taiwan/.test(IN.join(' ')))out.fail.push("INTRO is still Bobo's. Fix: write "+nm+"'s own")}
 if(!HOTEL)out.fail.push('HOTEL missing');DAYS.forEach(d=>{if(!HOTEL[d.hotel])out.fail.push('Unknown hotel key '+d.hotel+' on '+d.date)});
 const shot=(name)=>{const c=document.createElement('canvas');c.width=128;c.height=92;const g=c.getContext('2d');
   const q=(a,b,w,h,col,al)=>{if(w<=0||h<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,h);g.globalAlpha=1};
   hdSky(q,10,false,0);hdScene(q,name,false,.5);return c.toDataURL()};
 const blank=shot('__none__');
 cities.forEach(c=>{if(shot(c)===blank)out.fail.push('No scene drawn for city "'+c+'" in hdScene()')});
 const rd=window.__rides();rd.bad.forEach(x=>out.fail.push(x));out.rides=rd.n;
 if(typeof hdPacked!=='function'||typeof packed!=='function')out.fail.push('No countdown-week suitcase (packed() and hdPacked()). Fix: keep them from the base');
 const q=()=>{};['ok','happy','sad','sleep','nap','yawn','shy'].forEach(f=>[0,1,2,3].forEach(s=>{
   try{const r=hdBobo(q,48,82,{stage:s,face:f,pearl:-1,fit:{body:'jacket',head:'beanie',umbrella:true,side:'camera'}},0);
     if(!r||r.left==null||r.top==null||r.w==null||r.h==null)out.fail.push('hdBobo must return {left,top,w,h} (face '+f+', stage '+s+')');
     else if(Math.abs(r.w-(20+s*4))>6||Math.abs(r.h-(24+s*6))>8)out.warn.push('Character size off the Bobo footprint at stage '+s+': '+r.w+'x'+r.h+' (aim '+(20+s*4)+'x'+(24+s*6)+')')}
   catch(e){out.fail.push('hdBobo crashed (face '+f+', stage '+s+'): '+e)}}));
 FOODS.filter(f=>f.k).forEach(f=>{try{hdAnim(q,f.id,3,48,82)}catch(e){out.fail.push('hdAnim crashed for food '+f.id+': '+e)}});
 try{looksSheet}catch(e){out.fail.push('looksSheet missing')}
 const fshot=(fn)=>{const c=document.createElement('canvas');c.width=128;c.height=92;const g=c.getContext('2d');const qq=(a,b,w,h,col,al)=>{if(w<=0||h<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,h);g.globalAlpha=1};
   try{fn(qq)}catch(e){return {n:-1,cols:0,err:String(e)}}const d=g.getImageData(0,0,128,92).data;let n=0;const cols=new Set();for(let i=0;i<d.length;i+=4)if(d[i+3]){n++;cols.add(d[i]+','+d[i+1]+','+d[i+2])}return{n,cols:cols.size,url:c.toDataURL()}};
 const straw=window.__STRAW,props={coffee:'coffee',boba:'boba',xlb:'steamer',noodles:'noodles',sweet:'cake'};
 FOODS.filter(f=>f.k).forEach(f=>{
   if(!(f.id==='boba'&&straw)){const a=fshot(q=>hdAnim(q,f.id,1,48,82)),b=fshot(q=>hdAnim(q,f.id,14,48,82));
     if(a.n<60||a.cols<2)out.fail.push('Food "'+f.n+'" is not drawn while eating (hdAnim "'+f.id+'": '+a.n+' px, '+a.cols+' colours; need 60+ px)');
     else if(a.cols<3)out.warn.push('Food "'+f.n+'" uses only '+a.cols+' colours: add a shade and an outline (foods.md)');
     else if(b.n<20)out.warn.push('Food "'+f.n+'" has almost nothing left half way through eating')}
   const m=fshot(q=>hdProp(q,props[f.id],60,60,0));if(m.n<40)out.fail.push('Feed menu icon for "'+f.n+'" (hdProp "'+props[f.id]+'") is missing or tiny');
   const bd=fshot(q=>hdBadge(q,f.id,60,40)),hb=fshot(q=>hdBadge(q,'__none__',60,40));if(bd.url===hb.url)out.fail.push('No heart-badge glyph for "'+f.id+'" in hdBadge');
   if(!f.zh||!f.say||!f.full)out.fail.push('Food "'+f.n+'" is missing its local name, eating line or full line')});
 const scenes=[...cities,window.__HOME];out.scenes={};scenes.forEach(n=>{const m=__sceneMetrics(n);out.scenes[n]=m;
   if(m.day.cover<12||m.day.colours<8)out.fail.push('Scene "'+n+'" is too plain (covers '+m.day.cover+'% with '+m.day.colours+' colours; Bobo\'s thinnest city is 14% / 9). Add the landmark detail from backgrounds.md');
   else if(m.day.cover<18||m.day.colours<10)out.warn.push('Scene "'+n+'" is on the thin side ('+m.day.cover+'%, '+m.day.colours+' colours). Most Bobo cities are 20%+ / 12+');
   if(m.night.glow<20)out.fail.push('Scene "'+n+'" has no night glow ('+m.night.glow+' lit pixels, need 20+): add lit windows, lanterns or lights');});
 const F=window.BOBO.FLIGHT;out.flight=F||null;
 if(!F||!F.FLY_AT||!F.LAND_AT||!F.HOME_AT)out.fail.push('Missing FLY_AT / LAND_AT / HOME_AT (window.BOBO.FLIGHT). See code-map.md section 2');
 else{const h=(F.LAND_AT-F.FLY_AT)/36e5;if(!(F.FLY_AT<F.LAND_AT&&F.LAND_AT<F.HOME_AT))out.fail.push('Flight moments out of order: need FLY_AT < LAND_AT < HOME_AT');
   else if(h<0.5||h>36)out.warn.push('Outbound flight is '+h.toFixed(1)+' h long. Check the UTC offsets in FLY_AT and LAND_AT');}
 out.dates=dates;out.cities=cities;out.title=document.title;return out})()
"""

OLD_DEFAULT = ['台灣', '加油', '乾杯', 'steamer', 'Raohe', 'LM9gVdLU']

def visible_texts(html):
    """(start offset, text) for every string literal in the scripts and every bit of HTML text or
    title/alt/aria-label value, skipping comments and bare ids like 'boba'. Offsets are in the original file."""
    out = []
    def scan(js, base, i, stop=None):
        prev, depth = '', 0
        while i < len(js):
            c = js[i]
            if stop and c == '}' and depth == 0: return i + 1
            if c == '{': depth += 1
            elif c == '}': depth -= 1
            if js.startswith('//', i): k = js.find('\n', i); i = k if k > 0 else len(js); continue
            if js.startswith('/*', i): k = js.find('*/', i + 2); i = k + 2 if k > 0 else len(js); continue
            if c in '\'"':
                k, buf = i + 1, []
                while k < len(js) and js[k] != c:
                    if js[k] == '\\': buf.append(js[k + 1:k + 2]); k += 2
                    else: buf.append(js[k]); k += 1
                t = ''.join(buf)
                if not re.fullmatch(r'[a-z0-9_\-:.#]*', t): out.append((base + i, t))
                i, prev = k + 1, c; continue
            if c == '`':
                k, buf, st = i + 1, [], i
                while k < len(js) and js[k] != '`':
                    if js[k] == '\\': buf.append(js[k + 1:k + 2]); k += 2
                    elif js.startswith('${', k): buf.append(' '); k = scan(js, base, k + 2, stop=True)
                    else: buf.append(js[k]); k += 1
                t = ''.join(buf)
                if not re.fullmatch(r'[a-z0-9_\-:.#\s]*', t): out.append((base + st, t))
                i, prev = k + 1, c; continue
            if c == '/' and prev in '(,=:[!&|?{};+-*%<>~^':
                k, cls = i + 1, False
                while k < len(js) and js[k] != '\n' and (js[k] != '/' or cls):
                    if js[k] == '\\': k += 2; continue
                    if js[k] == '[': cls = True
                    elif js[k] == ']': cls = False
                    k += 1
                i, prev = k + 1, '/'; continue
            if not c.isspace(): prev = c
            i += 1
        return i
    for m in re.finditer(r'<script[^>]*>(.*?)</script>', html, re.S):
        scan(m.group(1), m.start(1), 0)
    no_js = re.sub(r'<script[^>]*>.*?</script>|<style[^>]*>.*?</style>|<!--.*?-->', lambda m: ' ' * len(m.group(0)), html, flags=re.S)
    for m in re.finditer(r'>([^<]+)<', no_js):
        if m.group(1).strip(): out.append((m.start(1), m.group(1)))
    for m in re.finditer(r'(?:title|alt|aria-label|content)="([^"]*)"', no_js): out.append((m.start(1), m.group(1)))
    return out

def leftovers(html, words):
    ws = list(dict.fromkeys([w.strip() for w in words.split(',') if w.strip()] + OLD_DEFAULT))
    texts, res = visible_texts(html), []
    for w in ws:
        pat = re.compile((r'\b' if w[0].isascii() and w[0].isalnum() else '') + re.escape(w) + (r'\b' if w[-1].isascii() and w[-1].isalnum() else ''), re.I)
        lines = sorted({html.count('\n', 0, st + mm.start()) + 1 for st, t in texts for mm in pat.finditer(t)})
        if lines: res.append((w, lines))
    return res

PP_FIX = 'Fix: keep the passport code from the base pet (showStamps to ppTap, addStamp in all three ways of stamping, drawPassport in draw())'
PP_NAMES = "DAYS.flatMap(d=>d.items.map(i=>[i[1],ppShort(i[1])])).filter(x=>x[1].length>10||!/^[A-Z0-9 .]*$/.test(x[1])).map(x=>x[0])"
def passport_static(html):
    """83/86: the passport is there, the 4-a-day cap is on every way of stamping, and no place name runs off its ribbon."""
    miss = [n for n in ('function drawPassport', 'function drawStamped', 'function addStamp', 'function ppTap', 'function ppShort', 'drawPassport(Q);else') if n not in html]
    if miss: return ['Stamps passport is missing (%s). %s' % (', '.join(miss), PP_FIX)]
    if html.count('addStamp(') < 4 or 'dayStamps(d.date)<4' not in html: return ['Stamps: the 4-a-day cap is not on every way of stamping (Here!, the plan\'s stamp buttons, "Did we make it"). ' + PP_FIX]
    return []
def passport_check(html, qp):
    fails = passport_static(html)
    if fails: return fails
    r = qp.evaluate("""()=>{const T=window.__T,s=T.st(),D=window.BOBO.DAYS,out=[],keep=s.stamps,d=D.find(x=>x.items.length>=5)||D[0],o=D.find(x=>x!==d)||d;
      s.stamps={};for(let i=0;i<Math.min(5,d.items.length);i++)addStamp(d.date+'_'+i);const n=Object.keys(s.stamps).length;
      if(d.items.length>=5&&n!==4)out.push('Stamps: '+n+' stamps on one day; the passport takes 4 a day');addStamp(o.date+'_0');
      act('stamp');if(T.md()!=='stamps'||T.si()!==0)out.push('Stamps does not open on the passport cover');
      const c=document.getElementById('c'),r=c.getBoundingClientRect(),tap=x=>c.dispatchEvent(new PointerEvent('pointerdown',{clientX:r.left+x*r.width/128,clientY:r.top+40*r.height/92,bubbles:true}));
      tap(64);if(T.si()!==1)out.push('Tapping the passport cover does not open it');
      if(o!==d){tap(100);if(T.si()!==2)out.push('Tapping the right page does not turn forward');tap(20);if(T.si()!==1)out.push('Tapping the left page does not turn back')}
      press('C');if(T.md()==='stamps')out.push('Back does not leave Stamps');s.stamps=keep;
      return out.concat(%s.slice(0,3).map(x=>'Stamp name too long for the ribbon: "'+x+'"'))}""" % PP_NAMES.replace('DAYS.', 'D.'))
    return [x + '. ' + PP_FIX if 'ribbon' not in x else x + '. Fix: keep ppShort (10 letters, A-Z 0-9)' for x in r]

def check_static(a):
    """check without a browser: what can be tested from the file alone; everything else is listed as skipped."""
    import subprocess, tempfile
    html = open(a.page, encoding='utf-8').read(); fails = []
    js = '\n'.join(re.findall(r'<script>([\s\S]*?)</script>', html))
    tf = tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8'); tf.write(js); tf.close()
    r = subprocess.run(['node', '--check', tf.name], capture_output=True, text=True)
    if r.returncode: fails.append('script syntax: ' + next((l for l in r.stderr.splitlines() if 'Error' in l), r.stderr.strip()[:200]))
    if "const PET_ID='bobo-base'" in html and '<title>Bobo Pixel Pet</title>' not in html: fails.append("PET_ID is still Bobo's: run tripdata")
    if not re.search(r"const SKILL_VERSION='\d+\.\d+\.\d+'", html): fails.append('SKILL_VERSION is missing. Fix: keep the const SKILL_VERSION line from the base pet')
    if not fails:
        res = run_pixels(a.page, [{'code': "q(0,0,1,1,JSON.stringify({days:DAYS.map(d=>d.date),souv:Object.keys(SOUV),intro:INTRO}),1);"}])[0]
        if res.get('error'): fails.append('trip data: ' + res['error'])
        else:
            d = json.loads(res['rects'][0][4])
            miss = [x for x in d['days'] if x not in d['souv']]
            if miss: fails.append('no souvenir for ' + ', '.join(miss))
            if not d['intro']: fails.append('INTRO is missing')
            for nm in ('hdScene', 'hdBobo'):
                rr = run_pixels(a.page, [{'code': "const n=hdSky(q,10,false,0);hdScene(q,'plain',n,.5);hdBobo(q,48,82,{stage:1,face:'ok',pearl:-1,scene:'plain'},0);"}])[0]
                if rr.get('error'): fails.append('drawing: ' + rr['error']); break
            rr = run_pixels(a.page, [{'code': "q(0,0,1,1,JSON.stringify(window.__rides()),1);"}], RIDE_JS)[0]
            fails += ['drawing: ' + rr['error']] if rr.get('error') else json.loads(rr['rects'][0][4])['bad']
    if not fails:
        fails += passport_static(html)
        if not fails:
            rr = run_pixels(a.page, [{'code': "SOUV;FOODS;Object.keys(SOUV).forEach((k,i)=>ppStamp(q,40,40,i%4,PP_INK[i%4],{s:k},'TEST'));PP_PROP.forEach((f,i)=>ppStamp(q,40,40,i%4,PP_INK[i%4],{f},'TEST'));q(0,0,1,1,JSON.stringify(" + PP_NAMES + "),1);"}])[0]
            if rr.get('error'): fails.append('passport drawing: ' + rr['error'])
            else: fails += ['Stamp name too long for the ribbon: "%s". Fix: keep ppShort (10 letters, A-Z 0-9)' % x for x in json.loads(rr['rects'][-1][4])[:3]]
    for f in fails: print('FAIL', f)
    print('SKIPPED (no browser): flights and scenes at every moment, Preview, text fitting on phones, taps, timeouts, the question guard, games. '
          'Open the pet in a browser to try these, and say so at hand-over.')
    print('RESULT %s (no-browser check, %d fails)' % ('FAIL' if fails else 'PARTIAL PASS', len(fails)))
    sys.exit(1 if fails else 0)

def cmd_check(a):
    if not has_browser(): return check_static(a)
    html = open(a.page, encoding='utf-8').read()
    code = re.sub(r'<!--.*?-->', '', html, flags=re.S)
    fails, warns = [], []
    if "const PET_ID='bobo-base'" in html and '<title>Bobo Pixel Pet</title>' not in html:
        fails.append("PET_ID is still Bobo's ('bobo-base'), so this pet would share saved progress with Bobo. Fix: run tripdata, or set const PET_ID='pet-<8 random letters or digits>'")
    if not re.search(r"const SKILL_VERSION='\d+\.\d+\.\d+'", html): fails.append('SKILL_VERSION is missing. Fix: keep the const SKILL_VERSION line from the base pet (it lets the pet be upgraded later)')
    with browser()() as p:
        b, pg, errs = open_page(p, a.page)
        pg.goto(url(a.page)); pg.wait_for_timeout(1500)
        pg.add_script_tag(content=METRIC_JS+RIDE_JS+'window.__HOME='+json.dumps(a.home)+';window.__STRAW='+('true' if 'DRINK_VIA_STRAW=true' in html.replace(' ','') else 'false')+';'); pg.add_script_tag(content='window.__R='+CHECK_JS.strip().rstrip(';')+';'); r = pg.evaluate('window.__R'); b.close()
        fails += r['fail']; warns += r['warn']
        if errs: fails += ['Page error on load: ' + e for e in errs]
        if not r['dates']:
            for f in fails: print('FAIL', f)
            sys.exit(1)
        tz = ZoneInfo(a.tz)
        d0 = datetime.date.fromisoformat(r['dates'][0]); d1 = datetime.date.fromisoformat(r['dates'][-1])
        moments = [datetime.datetime.combine(d0 - datetime.timedelta(days=7), datetime.time(10), tz)]
        d = d0
        while d <= d1:
            for h in (7, 10, 15, 21):
                moments.append(datetime.datetime.combine(d, datetime.time(h), tz))
            d += datetime.timedelta(days=1)
        moments.append(datetime.datetime.combine(d1 + datetime.timedelta(days=2), datetime.time(10), tz))
        moments = [(m, None) for m in moments]
        F = r.get('flight')
        if F and F.get('FLY_AT') and F.get('LAND_AT') and F.get('HOME_AT') and F['FLY_AT'] < F['LAND_AT'] < F['HOME_AT']:
            ms = lambda v: datetime.datetime.fromtimestamp(v / 1000, datetime.timezone.utc)
            fa, la, ha = ms(F['FLY_AT']), ms(F['LAND_AT']), ms(F['HOME_AT'])
            mn = datetime.timedelta(minutes=1)
            land_local = la.astimezone(tz).date().isoformat(); home_local = ha.astimezone(tz).date().isoformat()
            if land_local not in (r['dates'][0], (d0 - datetime.timedelta(days=1)).isoformat()):
                warns.append('Landing (LAND_AT) is on %s destination time, but the plan starts %s' % (land_local, r['dates'][0]))
            if home_local != r['dates'][-1]:
                fails.append('The flight home (HOME_AT) is on %s destination time, but the last plan day is %s. The Airport and Business scenes need them to match' % (home_local, r['dates'][-1]))
            moments += [(fa - datetime.timedelta(days=8), 'home'), (fa - datetime.timedelta(days=3), 'packed'), (fa - 30 * mn, 'packed'), (fa + 10 * mn, 'Air'),
                        (fa + (la - fa) / 2, 'Air'), (la - 10 * mn, 'Air'), (la + 10 * mn, '!Air'),
                        (ha - 30 * mn, 'Airport'), (ha + 30 * mn, 'Business'), (ha + (la - fa) + 3 * 60 * mn, '!Business')]
        b = launch(p)
        # every moment on one page: the clock is moved forward instead of reloading (much faster)
        isos = [m.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ') for m, _e in moments]
        ctx = b.new_context(viewport={'width': 400, 'height': 800}); pg = ctx.new_page(); allerr = []
        pg.on('pageerror', lambda e: allerr.append(str(e)))
        pg.add_init_script(MOVE_MOCK % ('Date.parse("%s")-real()' % isos[0]))
        pg.goto(url(a.page)); pg.wait_for_timeout(250)
        for (m, exp), iso in zip(moments, isos):
            n0 = len(allerr)
            pg.evaluate('(iso)=>{window.__OFF+=Date.parse(iso)-Date.now()}', iso)
            pg.add_script_tag(content='for(let i=0;i<3;i++)tick();clocks();idleLines(tw());qList(tw());')  # what a fresh load runs
            errs = allerr[n0:]
            if exp:
                got = pg.evaluate("(()=>{const t=tw();return{w:where(t),fp:flightProgress(),z:t.zone,line:idleLines(t)[0],pk:typeof packed==='function'&&packed(t)}})()")
                lbl = 'Flight check at %s UTC (%s %s)' % (m.astimezone(datetime.timezone.utc).strftime('%d %b %H:%M'), m.astimezone(tz).strftime('%d %b %H:%M'), a.tz)
                if exp == '!Business':
                    if got['w'] == 'Business': fails.append('%s, 3 h after the flight home lands: still in the Business scene. Keep HOME_DONE and phase() from the base' % lbl)
                elif exp == '!Air':
                    if got['w'] == 'Air' or got['z'] == 'SYD': fails.append('%s, just after landing: still in the air (scene %s). LAND_AT is wrong' % (lbl, got['w']))
                elif exp in ('home', 'packed'):  # 78: the week before take-off is the home scene plus the packed suitcase
                    if got['w'] != a.home or got['pk'] != (exp == 'packed'): fails.append('%s: expected the home scene "%s" %s the packed suitcase, got "%s" %s it. Fix: where() returns home before take-off, and packed() is true only from PRE_FROM to FLY_AT' % (lbl, a.home, 'with' if exp == 'packed' else 'without', got['w'], 'with' if got['pk'] else 'without'))
                elif got['w'] != exp:
                    fails.append('%s: expected the "%s" scene, got "%s". Check FLY_AT / LAND_AT / HOME_AT and where()' % (lbl, exp, got['w']))
                elif exp == 'Air' and not (0 <= got['fp'] <= 1):
                    fails.append('%s: flightProgress() is %s mid-flight' % (lbl, got['fp']))
            fails += ['Error at %s %s: %s' % (m.strftime('%d %b %H:%M'), a.tz, e) for e in errs]
        ctx.close()
        # Talk smoke test: open Talk mid-trip and press each quick button, then ask one typed question (no AI)
        mid = datetime.datetime.combine(d0 + datetime.timedelta(days=min(1, (d1 - d0).days)), datetime.time(11), tz)
        ctx = b.new_context(viewport={'width': 400, 'height': 800}); pg = ctx.new_page(); errs = []; real_font(ctx)
        pg.on('pageerror', lambda e, errs=errs: errs.append(str(e)))
        pg.add_init_script(MOCK % ('Date.parse("%s")-real()' % mid.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')))
        pg.set_default_timeout(5000); pg.goto(url(a.page)); pg.wait_for_timeout(300)
        try:
            woff = pg.evaluate("window.BOBO.EXTRAS.weather==='off'")
            pg.click('#C'); pg.wait_for_timeout(80)
            if woff == (pg.locator('.qk button:has-text("Weather")').count() > 0): fails.append('Talk\'s Weather button should show only when weather is on. Keep the QUICK filter from the base')
            pg.click('#C'); pg.wait_for_timeout(60)
            for k in ('Next stop', 'Tomorrow') + (() if woff else ('Weather',)):
                pg.click('#C'); pg.wait_for_timeout(80)
                pg.click('.qk button:has-text("%s")' % k); pg.wait_for_timeout(80)
                txt = pg.inner_text('#t').strip()
                if not txt: fails.append('Talk: the %s button gave an empty answer' % k)
                pg.click('#C'); pg.wait_for_timeout(60)
            pg.click('#C'); pg.wait_for_timeout(80); pg.fill('#q', 'where is our hotel tonight'); pg.press('#q', 'Enter'); pg.wait_for_timeout(150)
            if 'trip planner' in pg.inner_text('#t'): warns.append('Talk could not answer "where is our hotel tonight" from the plan. Check HOTEL and DAYS')
        except Exception as e:
            fails.append('Talk does not open or its buttons are missing: ' + str(e).splitlines()[0])
        fails += ['Talk error: ' + e for e in errs]
        try:
            pg.click('#C') if pg.inner_text('#lc') == 'Back' else None
            pg.evaluate("act('feed')"); pg.evaluate('uiAt-=61e3;tick()')
            if pg.inner_text('#lc') != 'Talk': fails.append('The food picker stays open after 1 minute without a tap. Keep the uiAt timeout line in tick() from the base')
        except Exception as e:
            fails.append('Message timeout test failed (keep uiAt, labels() and tick() from the base): ' + str(e).splitlines()[0])
        try:
            asks = pg.evaluate(r"""(()=>{const src=idleLines.toString(),out=[];let i=0;
              while(i<src.length){const q=src[i];if(q==="'"||q==='"'){let j=i+1,v='';while(j<src.length&&src[j]!==q){if(src[j]==='\\'){v+=src[j+1];j+=2}else v+=src[j++]}if(/[A-Za-z\u00C0-\uFFFF…]\s*\?$/.test(v))out.push(v);i=j+1}else i++}return out})()""")
            for v in asks[:5]: fails.append('Idle line looks like a question but can\'t be answered: "%s". Make it a statement (or a real question in qList())' % v)
        except Exception as e:
            fails.append('Idle line test failed: ' + str(e).splitlines()[0])
        try:
            bw, bh = pg.eval_on_selector('#ib', 'e=>[e.getBoundingClientRect().width,e.getBoundingClientRect().height]')
            for i, want in ((0, 'OK'), (1, 'Start')):
                pg.click('#ib', position={'x': (12 + i * 20) * bw / 128, 'y': bh / 2}); pg.wait_for_timeout(60)
                if pg.inner_text('#lb') != want: fails.append('Tapping icon %d does not open it. Keep the touch code from the base' % (i + 1))
                pg.click('#ib', position={'x': 72 * bw / 128, 'y': bh / 2}); pg.wait_for_timeout(60)
                if pg.inner_text('#lc') != 'Talk': fails.append('Tapping an icon on an open screen does not go back home. Keep the touch code from the base')
            pg.click('#ib', position={'x': 12 * bw / 128, 'y': bh / 2}); pg.wait_for_timeout(60)
            cw, ch = pg.eval_on_selector('#c', 'e=>[e.getBoundingClientRect().width,e.getBoundingClientRect().height]')
            pg.click('#c', position={'x': 15 * cw / 128, 'y': 40 * ch / 92}); pg.wait_for_timeout(60)
            if pg.inner_text('#lc') != 'Talk': fails.append('Tapping a food in the food picker does not eat it. Keep the touch code from the base')
            if pg.evaluate("typeof SAVE_KEY==='undefined'||SAVE_KEY==='bobo2'||!localStorage.getItem(SAVE_KEY)"): fails.append('Progress is not saved in the pet\'s own slot (SAVE_KEY). Keep the save code from the base')
            if pg.evaluate('tapScene(120,50);jig&&jig.kind') != 'burst' or pg.inner_text('#t') not in ('Ooh!',): fails.append('Tapping the scenery gives no surprise (sparkle burst and "Ooh!"). Keep tapScene() and fxProps() from the base')
        except Exception as e:
            fails.append('Touch test failed (keep the touch code from the base): ' + str(e).splitlines()[0])
        try:
            pg.set_viewport_size({'width': 360, 'height': 800}); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(100)
            t = pg.evaluate(TEXT_JS)
            pg.set_viewport_size({'width': 400, 'height': 800})
            for x in t['bad'][:8]: fails.append('Text does not fit the 3-line box: ' + x + '. Fix: shorten it, or keep pages() from the base')
            for x in t['split'][:4]: fails.append('Brackets split across pages: ' + x + '. Keep pages() from the base')
            for x in t['cut'][:4]: warns.append('Message is cut after 5 pages, shorten it: ' + x)
        except Exception as e:
            fails.append('Text fit test failed (keep pages() and show() from the base): ' + str(e).splitlines()[0])
        # Preview: open the plan, tap a stop, check the pet jumps there, then comes back with Now and saves nothing
        n_err = len(errs)
        if pg.locator('#pvNow').count() == 0:
            fails.append('Preview is missing: the plan stops can\'t be tapped to jump to that moment (no #pvNow button)')
        else:
            try:
                pg.click('#C') if pg.inner_text('#lc') == 'Back' else None
                before = pg.inner_text('#clk'); ls0 = pg.evaluate("localStorage.getItem(typeof SAVE_KEY==='string'?SAVE_KEY:'bobo2')")
                pg.evaluate('openDrawer()'); pg.wait_for_timeout(80)
                for chip, want in (('Flight out', 'Air'), ('Flight home', 'Business'), ('Countdown', a.home + '+suitcase')):
                    pg.evaluate('openDrawer()'); pg.click('#drP button:has-text("%s")' % chip); pg.wait_for_timeout(80)
                    got = pg.evaluate("where(tw())+(typeof packed==='function'&&packed(tw())?'+suitcase':'')")
                    if got != want: fails.append('Preview "%s" shows the "%s" scene, expected "%s"' % (chip, got, want))
                n = 0
                for d in r['dates']:
                    pg.evaluate('openDrawer()'); pg.click('#drT button[data-k="%s"]' % d); pg.wait_for_timeout(40)
                    stops = pg.locator('#drB .pv'); n += stops.count()
                    if stops.count():
                        stops.first.click(); pg.wait_for_timeout(60)
                        if pg.evaluate('tw().key') != d: fails.append('Preview of the first stop on %s lands on %s' % (d, pg.evaluate('tw().key')))
                if not n: fails.append('Preview: no plan stop can be tapped')
                reached = set(pg.evaluate("(()=>{const L=pvList(),o=[];L.forEach((x,i)=>{pvGo(L,i);o.push(where(tw()))});return o})()"))
                m = re.search(r"sec\('Backgrounds'\);\s*\[(.*?)\]\.forEach", html, re.S)
                looks = set(re.findall(r"\['[^']*','([^']+)',\d+\]", m.group(1))) if m else set()
                for sc in sorted(looks - reached - {'plain'}):
                    fails.append('Scene "%s" is in the look book but never shows at any Preview moment. Fix where() (a special spot needs a time window on a plan day) or the city name in DAYS' % sc)
                if not looks: warns.append('Could not read the look book background list, so scene reach was not checked')
                # 61: a special spot's "night" tile only if its time window reaches night
                tiles = re.findall(r"\['([^']*)','([^']+)',(\d+)\]", m.group(1)) if m else []
                cities = set(pg.evaluate('window.BOBO.DAYS.map(d=>d.city)')) | {a.home, 'Pre', 'Air', 'Airport', 'Business', 'plain'}
                for lbl, sc, hh in tiles:
                    if sc in cities or sc not in reached or not (int(hh) >= 19 or int(hh) < 6): continue
                    ok = pg.evaluate("""(sc)=>window.BOBO.DAYS.some(d=>{for(let m=0;m<1440;m+=30){const h=m/60|0;if(h>=6&&h<19)continue;if(where({zone:'TPE',key:d.date,h,m:m%60,mins:m})===sc)return true}return false})""", sc)
                    if not ok: fails.append('Look-book tile "%s" can never show: "%s" only appears in the day. Drop the tile, or widen its time window into the evening' % (lbl, sc))
                pg.click('#pvNow'); pg.wait_for_timeout(80)
                if pg.is_visible('#pvNow') or pg.inner_text('#lc') != 'Talk': fails.append('Preview: the Now button does not return the pet to now')
                keep = lambda v: {k: x for k, x in json.loads(v or '{}').items() if k in ('feeds', 'stamps', 'todos', 'games', 'litter')}
                if keep(pg.evaluate("localStorage.getItem(typeof SAVE_KEY==='string'?SAVE_KEY:'bobo2')")) != keep(ls0): fails.append('Preview changed the saved progress (it must be look only)')
            except Exception as e:
                fails.append('Preview failed: ' + str(e).splitlines()[0])
        fails += ['Preview error: ' + e for e in errs[n_err:]]
        ctx.close()
        miss = []
        ctx = b.new_context(viewport={'width': 400, 'height': 800}); pg = ctx.new_page(); first = True
        for hh, want in (('08:30', 'coffee'), ('15:00', 'snack'), ('19:00', 'treat')):
            m = datetime.datetime.combine(d0 + datetime.timedelta(days=min(1, (d1 - d0).days)), datetime.time.fromisoformat(hh), tz)
            iso = m.astimezone(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
            if first:
                pg.add_init_script(MOVE_MOCK % ('Date.parse("%s")-real()' % iso)); pg.goto(url(a.page)); pg.wait_for_timeout(200); first = False
            else:
                pg.evaluate('(iso)=>{window.__OFF+=Date.parse(iso)-Date.now()}', iso)
            try:
                if want not in pg.evaluate('qList(tw()).map(q=>q.id)'): miss.append(want + ' at ' + hh)
            except Exception as e: miss.append(want + ' (' + str(e).splitlines()[0] + ')')
        ctx.close()
        if miss: fails.append('Food asks missing: ' + ', '.join(miss) + '. Keep the coffee, snack and treat lines in qList() and the food k letters c, b, x, s')
        # 85d + 84: tests that need the pet's inner state run on a copy with a small hook (the pet's code sits in a block)
        qf = os.path.join(os.path.dirname(os.path.abspath(a.page)), '.hookcheck.html')
        try:
            hook = 'window.__T={quizQ,boxFits,tq:()=>txtQ,setGame:g=>{game=g},nowMs,st:()=>st,si:()=>stampI,md:()=>mode};\nwindow.BOBO='
            if html.count('window.BOBO=') != 1 or 'function quizQ' not in html: raise RuntimeError('quizQ or window.BOBO not found. Keep the quiz code (quizQ, quizPages, boxFits) from the base pet')
            open(qf, 'w', encoding='utf-8').write(html.replace('window.BOBO=', hook))
            qc = b.new_context(viewport={'width': 360, 'height': 780}); qp = qc.new_page(); qe = []; qp.on('pageerror', lambda e: qe.append(str(e))); real_font(qp)
            qp.goto(url(qf)); qp.wait_for_timeout(1200)
            # 85d: a save with fewer fields must load with the newer fields at their defaults
            want = set(qp.evaluate('Object.keys(window.__T.st())'))
            qp.evaluate("()=>localStorage.setItem(SAVE_KEY,JSON.stringify({feeds:{}}))"); qp.reload(); qp.wait_for_timeout(800)
            got = set(qp.evaluate('window.__T?Object.keys(window.__T.st()):[]'))
            if want - got: fails.append('Old saves: loading a save without %s breaks the pet. Fix: add new fields with a default in st, never rename or remove one, and load with {...st,...saved}' % ', '.join(sorted(want - got)))
            qp.evaluate("()=>localStorage.removeItem(SAVE_KEY)"); qp.reload(); qp.wait_for_timeout(800)
            # 84: quiz paging. 60 questions at 360 px: every page fits the 3-line box and tapping pages
            qr = qp.evaluate("""()=>{const T=window.__T,out=[];for(let i=0;i<60;i++){T.setGame({type:'quiz',n:i,score:0,end:T.nowMs()+120000});T.quizQ();const q=T.tq();
              for(const x of q)if(!T.boxFits(x))out.push('does not fit: '+x);
              if(q.length>1){const e=document.getElementById('t'),t0=e.textContent;e.click();if(e.textContent===t0)out.push('tapping did not page: '+q[0])}}
              T.setGame(null);return out}""")
            if qr: fails.append('Quiz: %d of 60 questions break the 3-line box (e.g. %s). Fix: keep quizPages and boxFits; a long question or answer must be split into pages' % (len(qr), qr[0][:70]))
            fails += passport_check(html, qp)
            fails += ['Page error in the save or quiz test: ' + e for e in qe]; qc.close()
        except Exception as e:
            fails.append('Save or quiz test failed: ' + str(e).splitlines()[0])
        finally:
            if os.path.exists(qf): os.remove(qf)
        b.close()
    if a.old:
        for w, lines in leftovers(html, a.old):
            warns.append('Leftover "%s" in text the traveller can see, lines %s' % (w, ','.join(map(str, lines[:12]))))
    if r.get('rides') and not a.quiet and not any('hdRide' in f for f in fails): print('OK Rides: in all %d scenes the pet is drawn on top, at every stage' % r['rides'])
    nfl = sum(1 for _m, e in moments if e) if r.get('dates') else 0
    if nfl and not a.quiet and not any(f.startswith('Flight') or 'FLY_AT' in f or 'HOME_AT' in f for f in fails):
        print('OK Flights: %d moments before, during and after both flights show the right scene' % nfl)
    if a.step == 2:  # the trip data step: drawing comes in Step 4, so list it as one line and judge the rest
        art = lambda f: bool(re.search(r'[Ss]cene|souvenir|Souvenir|[Ff]ood |night glow|too plain|look book|Look-book|hdScene', f))
        later = [f for f in set(fails) if art(f)]; fails = [f for f in fails if not art(f)]; warns = [w for w in warns if not art(w)]
        if later: print('LATER %d drawing items (scenes, souvenirs, foods) are expected to fail until Step 4' % len(later))
    for f in sorted(set(fails)): print('FAIL', f)
    for w in warns: print('WARN', w)
    print('RESULT', 'PASS' if not fails else 'FAIL', '(%d fails, %d warnings)%s' % (len(set(fails)), len(warns), ' for Step 2' if a.step == 2 else ''))
    sys.exit(1 if fails else 0)

TEXT_JS = r"""(()=>{const {FOODS,PHR,SOUV,DAYS,TODOS}=window.BOBO;const out=[];const add=(k,s)=>{if(s)out.push([k,String(s)])};
 FOODS.forEach(f=>{if(f.say)add('food',f.say+' '+f.zh);if(f.full)add('food',f.full);if(f.k)add('food picker',f.n+' (3/3 today) · '+f.zh)});
 PHR.forEach(p=>add('phrase','Phrase of the day: '+p[0]+' '+p[1]+' = '+p[2]));
 Object.values(SOUV).forEach(v=>add('souvenir','Look what I found! '+v[0]+'. Into the basket it goes!'));
 DAYS.forEach(d=>d.items.forEach(i=>{if(i[0]){add('plan','Next '+i[0]+' '+i[1]);add('question','Did we make it to '+i[1]+'?')}}));
 TODOS.forEach(z=>add('to-do','Have you done this? '+z[1]));
 const T=document.getElementById('t'),bad=[],cut=[],split=[];
 out.forEach(([k,s])=>{const P=pages(s);if(P.at(-1).endsWith('…')&&!s.endsWith('…'))cut.push(k+' "'+s.slice(0,40)+'…"');
  P.forEach(x=>{if(x.split('(').length!==x.split(')').length)split.push(k+' "'+x+'"');
   for(const sh of [1,.95]){T.style.width=sh===1?'':(T.getBoundingClientRect().width*sh)+'px';T.textContent=x;if(T.scrollHeight>T.clientHeight+1||T.scrollWidth>T.clientWidth+1){bad.push(k+' "'+x+'"');break}}T.style.width=''})});
 return {bad,cut,split}})()"""

SCENES_JS = r"""
(()=>{document.querySelectorAll('body > *:not(script)').forEach(e=>e.style.display='none');
const box=document.createElement('div');box.style.cssText='position:absolute;left:0;top:0;width:1100px;box-sizing:border-box;font:14px system-ui;padding:12px;background:#f6f3ea;color:#222';document.body.appendChild(box);
(window.__NAMES||[]).forEach(n=>{const m=__sceneMetrics(n);const h=document.createElement('h3');h.textContent=n+'  ·  day '+m.day.cover+'% / '+m.day.colours+' colours  ·  night glow '+m.night.glow;h.style.margin='14px 0 6px';box.appendChild(h);
 const row=document.createElement('div');row.style.cssText='display:grid;grid-template-columns:1fr 1fr;gap:10px';box.appendChild(row);
 [10,21].forEach(hr=>{const c=document.createElement('canvas');c.width=128;c.height=92;c.style.cssText='width:100%;image-rendering:pixelated;border-radius:6px';const g=c.getContext('2d');
  const q=(a,b,w,hh,col,al)=>{if(w<=0||hh<=0)return;g.globalAlpha=al==null?1:al;g.fillStyle=col;g.fillRect(a,b,w,hh);g.globalAlpha=1};
  const night=hdSky(q,hr,false,0);hdScene(q,n,night,.5);hdGround(q,night,n);hdBobo(q,48,82,{stage:1,face:'ok',pearl:-1,scene:n},0);row.appendChild(c)})})})();
"""

def cmd_scenes(a):
    if not has_browser(): return nb_scenes(a)
    with browser()() as p:
        b, pg, errs = open_page(p, a.page, width=1100)
        pg.goto(url(a.page)); pg.wait_for_timeout(1200)
        pg.add_script_tag(content=METRIC_JS + 'window.__NAMES=' + json.dumps([n.strip() for n in a.names.split(',') if n.strip()]) + ';')
        pg.add_script_tag(content=SCENES_JS); pg.wait_for_timeout(300)
        pg.locator('body > div').last.screenshot(path=a.out); b.close()
    finish(a.out, 'SCENES_PNG', 'bobo-scenes.png', not a.no_ref); [print('ERROR', e) for e in errs]

def cmd_foods(a):
    if not has_browser(): return nb_foods(a)
    with browser()() as p:
        b, pg, errs = open_page(p, a.page, width=1000)
        pg.goto(url(a.page)); pg.wait_for_timeout(1200)
        straw = 'DRINK_VIA_STRAW=true' in open(a.page, encoding='utf-8').read().replace(' ', '')
        pg.add_script_tag(content='window.__STRAW=' + ('true' if straw else 'false') + ';')
        pg.add_script_tag(content=FOODS_JS); pg.wait_for_timeout(300); only(pg, a)
        pg.locator('body > div').last.screenshot(path=a.out); b.close()
    finish(a.out, 'FOODS_PNG', 'bobo-foods.png', not a.no_ref); [print('ERROR', e) for e in errs]

def grid(ims, caps, out, cols):
    from PIL import Image, ImageDraw
    w, h = ims[0].size; rows = (len(ims) + cols - 1) // cols
    o = Image.new('RGB', (cols * (w + 10), rows * (h + 46)), '#f6f3ea'); d = ImageDraw.Draw(o)
    for i, (im, cap) in enumerate(zip(ims, caps)):
        x, y = (i % cols) * (w + 10), (i // cols) * (h + 46); o.paste(im, (x, y))
        for j, line in enumerate(cap.split('\n')[:3]): d.text((x + 2, y + h + 2 + j * 13), line[:60], fill='#222')
    o.save(out)

def shot(pg):
    import io
    from PIL import Image
    r = pg.eval_on_selector('#c', 'e=>{const r=e.getBoundingClientRect();return[r.x,r.y,r.width,r.height]}')
    return Image.open(io.BytesIO(pg.screenshot(clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]}))).convert('RGB')

def at_page(p, page, iso):
    b = launch(p)
    pg = b.new_page(viewport={'width': 400, 'height': 800}); errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(MOVE_MOCK % (('Date.parse("%s")-real()' % iso) if iso else '0')); real_font(pg)
    pg.goto(url(page)); pg.wait_for_timeout(800); return b, pg, errs

def cmd_games(a):
    """Start each of the five games, let it run 1.5 s, and show them side by side with their text."""
    ims, caps = [], []
    with browser()() as p:
        b, pg, errs = at_page(p, a.page, a.at)
        names = pg.evaluate('(window.BOBO&&window.BOBO.GAMES)||[]')
        for i in range(5):
            try:
                pg.evaluate("act('play')"); [pg.evaluate("press('A')") for _ in range(i)]; pg.evaluate("press('B')"); pg.wait_for_timeout(1500)
                ims.append(shot(pg)); caps.append('%d. %s\n%s' % (i + 1, names[i] if i < len(names) else '', pg.inner_text('#t').replace('\n', ' ')))
                pg.evaluate('exitGame()'); pg.wait_for_timeout(200)
            except Exception as e: errs.append('game %d: %s' % (i + 1, str(e).splitlines()[0]))
        b.close()
    if ims: grid(ims, caps, a.out, 5); print('GAMES_PNG', a.out)
    [print('ERROR', e) for e in errs]

def cmd_walk(a):
    """The Preview walk-through as one picture: the pet at every Preview moment (each stop, the flights, countdown, home)."""
    ims, caps = [], []
    with browser()() as p:
        b, pg, errs = at_page(p, a.page, None)
        n = pg.evaluate('pvList().length')
        for i in range(n):
            pg.evaluate('(i)=>{const L=pvList();pvGo(L,i);for(let k=0;k<3;k++)tick()}', i); pg.wait_for_timeout(60)
            ims.append(shot(pg).resize((256, 184)))
            caps.append('%s  %s  %s\n%s' % (pg.evaluate('tw().key'), pg.inner_text('#clk'), pg.evaluate('where(tw())'), pg.inner_text('#t').replace('\n', ' ')))
        b.close()
    if ims: grid(ims, caps, a.out, 4); finish(a.out, 'WALK_PNG')
    [print('ERROR', e) for e in errs]

def run_cmd(f, **kw):
    """Run another render.py command inside a bundled one; returns its exit code."""
    try: f(argparse.Namespace(**kw)); return 0
    except SystemExit as e: return e.code or 0

def check_args(page, tz, home, step=0, quiet=True):
    return dict(page=page, tz=tz, home=home, old='', quiet=quiet, step=step)

def cmd_setup(a):
    """Step 0 in one call: the readiness check, then a fresh copy of the base pet in work/pet."""
    import shutil
    rc = run_cmd(cmd_preflight, allow_no_browser=True)
    if rc:
        print('SETUP STOP: the readiness check failed (code %s), so nothing was copied. Fix what it says, then run setup again.' % rc); sys.exit(rc)
    dst = os.path.join(a.work, 'pet')
    if os.path.exists(os.path.join(dst, 'index.html')): print('SETUP kept the existing ' + dst); return
    shutil.copytree(os.path.join(SKILL_DIR, 'assets', 'base'), dst, dirs_exist_ok=True)
    print('SETUP base pet copied to ' + dst)

def cmd_show(a):
    """Print one function, one const statement or one scene of the pet, instead of paging through the file."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import apply as AP
    s = open(a.page, encoding='utf-8').read()
    for name in a.names.split(','):
        name = name.strip(); sp = None
        for f in (lambda: AP.span_function(s, name), lambda: AP.span_const(s, name)):
            r = f()
            if not r[1]: sp = r[0]; break
        if sp is None:
            r = AP.span_scene(s, name)
            if r and not r[1] and not r[2]: sp = r[0]
        if sp is None: print('SHOW not found: %s (a function, a const or a scene in hdScene)' % name); continue
        line = s.count('\n', 0, sp[0]) + 1
        print('SHOW %s, line %d:' % (name, line)); print(s[sp[0]:sp[1]]); print()

def cmd_review(a):
    """Step 4 in one call per part: apply the part's edits, check, then render the part beside Bobo's reference."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import subprocess
    if a.edits:
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'apply.py'), a.page, a.edits], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode: print('REVIEW STOP: nothing was applied, fix the edits first'); sys.exit(1)
    import io, contextlib
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf): run_cmd(cmd_check, **check_args(a.page, a.tz, a.home))
    mine = {'scenes': r'[Ss]cene|night glow|too plain|[Ll]ook-book|look book|hdScene', 'foods': r'[Ff]ood|FOODS|eat', 'looks': r'.'}[a.part]
    other = 0
    for line in buf.getvalue().splitlines():
        if line.startswith(('FAIL', 'WARN')) and not re.search(mine, line): other += 1; continue
        if not line.startswith('RESULT'): print(line)
    print('CHECK %s: %s' % (a.part, 'no problems' if not any(l.startswith(('FAIL', 'WARN')) and re.search(mine, l) for l in buf.getvalue().splitlines()) else 'fix the lines above') + (' (%d other items belong to later parts)' % other if other else ''))
    work = os.path.dirname(os.path.dirname(os.path.abspath(a.page)))
    out = os.path.join(work, a.part + '.png')
    if a.part == 'scenes': run_cmd(cmd_scenes, page=a.page, names=a.names, out=out, no_ref=False)
    elif a.part == 'foods': run_cmd(cmd_foods, page=a.page, out=out, only=a.only, no_ref=False)
    else: run_cmd(cmd_looks, page=a.page, out=out, only=a.only)
    if a.part in ('scenes', 'foods'):
        print('NEXT look at the -vs-bobo picture, then write work/%s.md with the self-review table (check fails at the end without it)' % a.part)

def cmd_final(a):
    """Step 6 in one call: icons, the games and the Preview walk-through pictures, the review files, and the full check."""
    work = os.path.dirname(os.path.dirname(os.path.abspath(a.page)))
    pet = os.path.dirname(os.path.abspath(a.page)); bad = []
    run_cmd(cmd_icons, page=a.page, out_dir=pet)
    if has_browser():
        run_cmd(cmd_games, page=a.page, out=os.path.join(work, 'games.png'), at=a.at)
        run_cmd(cmd_walk, page=a.page, out=os.path.join(work, 'walk.png'))
    else: print('SKIPPED (no browser) games.png and walk.png: open the pet in a browser and try each game and Preview once')
    for part in ('scenes', 'foods'):
        f = os.path.join(work, part + '.md')
        if not os.path.exists(f) or open(f, encoding='utf-8').read().count('|') < 6: bad.append('work/%s.md has no self-review table: look at %s-vs-bobo.png and write it' % (part, part))
    for x in bad: print('FAIL', x)
    code = run_cmd(cmd_check, **check_args(a.page, a.tz, a.home, quiet=False))
    print('NEXT look at ' + ('games.png and every walk page' if has_browser() else 'the pet in a browser') + (' (fix the FAILs first)' if bad or code else ''))
    if bad or code: sys.exit(1)

def cmd_icons(a):
    import base64, io
    from PIL import Image
    errs = []
    if has_browser():
        with browser()() as p:
            b, pg, errs = open_page(p, a.page)
            pg.goto(url(a.page)); pg.wait_for_timeout(1200)
            pg.add_script_tag(content=ICON_JS); data = pg.evaluate('window.__ICON'); b.close()
        im = Image.open(io.BytesIO(base64.b64decode(data.split(',')[1]))).convert('RGB')
    else:
        body = ICON_JS.split("q(0,0,64,64", 1)[1].split(";window.__ICON")[0]
        r = run_pixels(a.page, [{'code': "q(0,0,64,64" + body + ";"}])[0]
        if r.get('error'): errs.append(r['error'])
        im = replay(r['rects'], 64, 64, 1)
    os.makedirs(a.out_dir, exist_ok=True)
    for name, size in [('apple-touch-icon.png', 180), ('icon-192.png', 192), ('icon-512.png', 512), ('icon-1024.png', 1024)]:
        im.resize((size, size), Image.NEAREST).save(os.path.join(a.out_dir, name))
    print('ICONS', a.out_dir); [print('ERROR', e) for e in errs]

TRIPDATA_HELP = """Write the trip data into the pet from a JSON plan, all or nothing. Every key is optional; only the keys you give are written.
{
 "hotels":   {"roma": "Your hotel in Roma Norte"},
 "days":     [{"date": "2027-03-12", "city": "Mexico City", "title": "Arrival", "hotel": "roma",
               "items": [["13:00", "Land at MEX", "Short practical note"], ["", "Untimed note", ""]]}],
 "sips":     {"2027-03-13": "Short drinks line"},           "sips_long": {"2027-03-13": "Longer drinks tip"},
 "todos":    [["tickets", "Book Casa Azul tickets", "2027-02-20"]],
 "phrases":  [["Hola", "OH-lah", "Hello"]],                "wishes": ["Sunny pyramids"],
 "flights":  {"fly": "2027-03-12T07:05:00-08:00", "land": "2027-03-12T12:55:00-06:00", "home": "2027-03-18T13:30:00-06:00"},
 "dest_utc_offset": -6,  "home_tz": "America/Los_Angeles",
 "home": "Los Angeles",  "clock_labels": ["MEX", "LA"],
 "weather":  "fetch",    "places": {"Los Angeles": [34.05, -118.24], "Mexico City": [19.43, -99.13]}
}
"home" is the home scene's name (also give it to hdScene and check --home). With "days", the weather fallback city,
the Christmas date (the trip's year) and Talk's "Hotels:" line are written too (hotel names from "hotels" if given).
Optional:
 "spots":   [{"name": "Gyeongbokgung", "date": "2027-05-07", "from": "09:30", "to": "12:00",
              "line": "Hanbok day at the palace!", "side": "camera"}]   special scenes: replaces every spot in
             where(), their idle lines and their outfit lines ("to", "line", "side" or "head" optional)
 "outfits": {"camera": "n seoul tower|busan tower", "chef": "jagalchi|gwangjang"}   place words in outfit()
To change a trip later: edit the plan and run tripdata again. No plan at hand? `tripdata --export page plan.json`
writes one from the pet."""

def tripdata_export(a, AP):
    """Read the trip back out of a pet into a plan file (for later changes when the plan isn't at hand)."""
    import subprocess, tempfile
    s = open(a.page, encoding='utf-8').read(); js = []
    for n in ('D', 'HOTEL', 'DAYS', 'SIPS', 'SIPS_LONG', 'TODOS', 'PHR', 'WISH', 'EXTRAS'):
        sp, err = AP.span_const(s, n)
        if err: print('FAIL export: ' + err); sys.exit(1)
        js.append(s[sp[0]:sp[1]])
    js.append('console.log(JSON.stringify({hotels:HOTEL,days:DAYS,sips:SIPS,sips_long:SIPS_LONG,todos:TODOS,phrases:PHR,wishes:WISH,weather:EXTRAS.weather,places:EXTRAS.places}))')
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False, encoding='utf-8') as f: f.write('\n'.join(js)); fn = f.name
    r = subprocess.run(['node', fn], capture_output=True, text=True)
    if r.returncode: print('FAIL export: ' + r.stderr.strip().splitlines()[-1]); sys.exit(1)
    P = json.loads(r.stdout)
    fl = re.search(r"FLY_AT=Date\.parse\(([^)]*)\),LAND_AT=Date\.parse\(([^)]*)\),HOME_AT=Date\.parse\(([^)]*)\)", s)
    if fl and all(x.strip()[0] in '"\'' for x in fl.groups()): P['flights'] = dict(zip(('fly', 'land', 'home'), [x.strip()[1:-1] for x in fl.groups()]))
    m = re.search(r'new Date\(ms\+(-?[\d.]+)\*36e5\)', s); P['dest_utc_offset'] = float(m.group(1)) if m else None
    if P['dest_utc_offset'] is not None and P['dest_utc_offset'] == int(P['dest_utc_offset']): P['dest_utc_offset'] = int(P['dest_utc_offset'])
    m = re.search(r"const sydFmt=new Intl\.DateTimeFormat\('[\w-]+',\{timeZone:'([^']+)'", s); P['home_tz'] = m.group(1) if m else None
    m = re.search(HOME_RE, s); P['home'] = m.group(1) if m else None
    m = re.search(r"'([^']*) ' ?\+hhmm\(twRaw\(\)\)\+\(syd\?' · ([^']*) '\+syd:''\)", s); P['clock_labels'] = [m.group(1), m.group(2)] if m else None
    spots = []
    for m in re.finditer(r"if\(t\.key==='(\d{4}-\d\d-\d\d)'&&t\.mins>=(\d+)\*60(?:\+(\d+))?(?:&&t\.mins<(\d+)\*60(?:\+(\d+))?)?\)return'([^']+)';", s):
        d, h1, m1, h2, m2, nm = m.groups(); x = {'name': nm, 'date': d, 'from': '%02d:%02d' % (int(h1), int(m1 or 0))}
        if h2: x['to'] = '%02d:%02d' % (int(h2), int(m2 or 0))
        L = re.search(r"if\(where\(t\)==='" + re.escape(nm) + r"'\)L\.unshift\((\"(?:[^\"\\\\]|\\\\.)*\"|'(?:[^'\\\\]|\\\\.)*')\);", s)
        if L:
            q = L.group(1)
            x['line'] = json.loads(q) if q[0] == '"' else q[1:-1].replace("\\'", "'")
        o = re.search(r"if\(wh==='" + re.escape(nm) + r"'&&!fit\.(side|head)\)fit\.\1='([^']+)';", s)
        if o: x[o.group(1)] = o.group(2)
        spots.append(x)
    P['spots'] = spots
    P['outfits'] = {it: w for w, kind, it in re.findall(r"if\(/([^/\n]*)/\.test\(txt\)\)fit\.(side|head)='([^']+)'", s)}
    json.dump(P, open(a.plan, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('OK plan written: %s (%d days, %d spots)' % (a.plan, len(P['days']), len(spots)))

HOME_RE = r"(?:\?'Pre':|return'Air';return)'([^']+)'"  # the home name in where() (older pets: ?'Pre':'<home>')

def cmd_tripdata(a):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import apply as AP
    if a.export: return tripdata_export(a, AP)
    P = json.load(open(a.plan, encoding='utf-8'))
    J = lambda v: json.dumps(v, ensure_ascii=False)
    s = open(a.page, encoding='utf-8').read(); fails = []
    def put(name, text):
        nonlocal s
        sp, err = AP.span_const(s, name)
        if err: fails.append(err); return
        s = s[:sp[0]] + text + s[sp[1]:]
    if 'hotels' in P: put('HOTEL', 'const HOTEL=' + J(P['hotels']) + ';')
    if 'days' in P:
        put('DAYS', 'const DAYS=[\n' + ',\n'.join('D(%s,%s,%s,%s,%s)' % (J(d['date']), J(d['city']), J(d.get('title', '')), J(d.get('hotel', '')), J(d.get('items', []))) for d in P['days']) + '];')
    if 'sips_long' in P: put('SIPS_LONG', 'const SIPS_LONG=' + J(P['sips_long']) + ';')
    if 'sips' in P: put('SIPS', 'const SIPS=' + J(P['sips']) + ';')
    if 'todos' in P: put('TODOS', 'const TODOS=' + J(P['todos']) + ';')
    if 'phrases' in P: put('PHR', 'const PHR=' + J(P['phrases']) + ';')
    if 'wishes' in P: put('WISH', 'const WISH=' + J(P['wishes']) + ';')
    if 'flights' in P:
        f = P['flights']; put('FLY_AT', 'const FLY_AT=Date.parse(%s),LAND_AT=Date.parse(%s),HOME_AT=Date.parse(%s);' % (J(f['fly']), J(f['land']), J(f['home'])))
    if P.get('dest_utc_offset') is not None:
        s2, n = re.subn(r'new Date\(ms\+-?[\d.]+\*36e5\)', 'new Date(ms+%s*36e5)' % P['dest_utc_offset'], s, count=1)
        if n != 1: fails.append('destination offset: twRaw line not found')
        s = s2
    if 'home_tz' in P:
        s2, n = re.subn(r"(const syd(?:Fmt|F)=new Intl\.DateTimeFormat\('[\w-]+',\{timeZone:)'[^']+'", lambda m: m.group(1) + "'" + P['home_tz'] + "'", s)
        if n != 2: fails.append('home time zone: expected the sydFmt and sydF lines, found %d' % n)
        s = s2
    if 'clock_labels' in P:
        dl, hl = P['clock_labels']
        s2, n = re.subn(r"'[^']*' ?\+hhmm\(twRaw\(\)\)\+\(syd\?' · [^']*'\+syd:''\)", lambda m: "%s+hhmm(twRaw())+(syd?%s+syd:'')" % (J(dl + ' ').replace('"', "'"), J(' · ' + hl + ' ').replace('"', "'")), s, count=1)
        if n != 1: fails.append('clock labels: the clocks() line not found')
        s = s2
    if 'home' in P:
        H = P['home'].replace("'", "\\'")
        sp, err = AP.span_function(s, 'where')
        if err: fails.append(err)
        else:
            body = s[sp[0]:sp[1]]; m = re.search(HOME_RE, body)
            if not m: fails.append("home name: where() has no return'Air';return'<home>'")
            else: s = s[:sp[0]] + body.replace("'" + m.group(1) + "'", "'" + H + "'") + s[sp[1]:]
        s2, n = re.subn(r"(function wxCity\(t,k\)\{if\(t\.zone==='SYD'&&\(!k\|\|k<=LAND_KEY\)\)return')[^']*'", lambda m: m.group(1) + H + "'", s, count=1)
        if n != 1: fails.append('home name: wxCity() not found')
        s = s2
        s2, n = re.subn(r"\['([^'(]+) \(home\)','\1',", lambda m: "['%s (home)','%s'," % (H, H), s, count=1)
        if n != 1: fails.append("home name: the look book's '(home)' tile not found")
        s = s2
    if 'days' in P and P['days']:
        D0 = P['days'][0]
        s2, n = re.subn(r"(const d=dayOf\(k\|\|t\.key\);return d\?d\.city:')[^']*'", lambda m: m.group(1) + D0['city'].replace("'", "\\'") + "'", s, count=1)
        if n != 1: fails.append('weather fallback city: wxCity() not found')
        s = s2
        s2, n = re.subn(r"const XMAS='\d{4}-12-25'", "const XMAS='%s-12-25'" % D0['date'][:4], s, count=1)
        if n != 1: fails.append('Christmas date: const XMAS not found')
        s = s2
        names = P.get('hotels') or {}
        runs = []
        for d in P['days']:
            if runs and runs[-1][0] == d.get('hotel'): continue
            runs.append([d.get('hotel'), d['date']])
        parts = []
        for i, (k, d1) in enumerate(runs):
            d2 = runs[i + 1][1] if i + 1 < len(runs) else P['days'][-1]['date']
            parts.append('%s (%d-%d)' % (names.get(k, k), int(d1[8:]), int(d2[8:])))
        s2, n = re.subn(r'\nHotels: [^\n]*', lambda m: '\nHotels: ' + ', '.join(parts) + '.', s, count=1)
        if n != 1: fails.append('Talk hotels line: "Hotels:" in ctx() not found')
        s = s2
    if 'spots' in P:
        hm = lambda v: '%d*60+%d' % (int(v[:2]), int(v[3:5]))
        sp, err = AP.span_function(s, 'where')
        if err: fails.append(err)
        else:
            body = s[sp[0]:sp[1]]
            old = re.findall(r"if\(t\.key==='\d{4}-\d\d-\d\d'&&t\.mins>=[\d*+]+(?:&&t\.mins<[\d*+]+)?\)return'([^']+)';", body)
            body = re.sub(r"if\(t\.key==='\d{4}-\d\d-\d\d'&&t\.mins>=[\d*+]+(?:&&t\.mins<[\d*+]+)?\)return'[^']+';", '', body)
            new = ''.join("if(t.key===%s&&t.mins>=%s%s)return%s;" % (J(x['date']).replace('"', "'"), hm(x['from']), ('&&t.mins<' + hm(x['to'])) if x.get('to') else '', J(x['name']).replace('"', "'")) for x in P['spots'])
            anchor = "if(t.key===LASTDAY&&nowMs()>=HOME_AT)return'Business';"
            if body.count(anchor) != 1: fails.append("spots: where() has no Business line to follow")
            else:
                s = s[:sp[0]] + body.replace(anchor, anchor + new) + s[sp[1]:]
                for nm in old:  # their idle and outfit lines go too
                    s = re.sub(r"\n[ \t]*if\(where\(t\)===" + re.escape(J(nm).replace('"', "'")) + r"\)L\.unshift\([^\n]*\);", '', s)
                    s = re.sub(r"\n[ \t]*if\(wh===" + re.escape(J(nm).replace('"', "'")) + r"&&!fit\.(?:side|head)\)fit\.(?:side|head)='[^']+';", '', s)
                ia = "if(where(t)==='Business')L.unshift("
                k = s.find(ia)
                if k < 0: fails.append('spots: the Business idle line not found')
                else:
                    e = s.index('\n', k)
                    s = s[:e] + ''.join("\n  if(where(t)===%s)L.unshift(%s);" % (J(x['name']).replace('"', "'"), J(x['line'])) for x in P['spots'] if x.get('line')) + s[e:]
                oa = "  if(((t.key===new Date(Date.parse(XMAS)"
                if s.count(oa) != 1: fails.append('spots: the Christmas outfit line to insert before not found')
                else:
                    add = ''.join("  if(wh===%s&&!fit.%s)fit.%s=%s;\n" % (J(x['name']).replace('"', "'"), w, w, J(x[w]).replace('"', "'")) for x in P['spots'] for w in ('side', 'head') if x.get(w))
                    s = s.replace(oa, add + oa)
    if 'outfits' in P:
        for item, words in P['outfits'].items():
            rx = re.compile(r"if\(/[^/\n]*/\.test\(txt\)\)fit\.(side|head)='" + re.escape(item) + "'")
            if len(rx.findall(s)) != 1: fails.append('outfits: no single place-word line for "%s" in outfit()' % item); continue
            w = (words or '(?!)').replace('/', '\\/').lower()
            s = rx.sub(lambda m: "if(/%s/.test(txt))fit.%s='%s'" % (w, m.group(1), item), s)
    if "const PET_ID='bobo-base'" in s:  # a new pet gets its own save slot (item 72)
        import secrets
        s = s.replace("const PET_ID='bobo-base'", "const PET_ID='pet-%s'" % secrets.token_hex(4), 1)
    if 'weather' in P or 'places' in P:
        put('EXTRAS', 'const EXTRAS={weather:%s,places:%s};' % (J(P.get('weather', 'off')).replace('"', "'"), J(P.get('places', {}))))
    if fails: [print('FAIL', f) for f in fails]; print('NOTHING WRITTEN'); sys.exit(1)
    ok, msg = AP.js_ok(s)
    if not ok: print('FAIL script syntax after writing the trip data: ' + msg); print('NOTHING WRITTEN'); sys.exit(1)
    open(a.page, 'w', encoding='utf-8').write(s)
    print('OK trip data written: ' + ', '.join(k for k in P))
    if getattr(a, 'edits', ''):
        import subprocess
        r = subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'apply.py'), a.page, a.edits], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode: print('The trip data is written; the edits were not applied. Fix them and run apply.py'); sys.exit(1)
    if getattr(a, 'tz', ''):
        run_cmd(cmd_check, **check_args(a.page, a.tz, a.home or 'Sydney', step=2))

ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest='cmd', required=True)
x = sp.add_parser('preflight'); x.add_argument('--allow-no-browser', action='store_true', help='pass when Node.js and Pillow can draw the pictures instead'); x.set_defaults(f=cmd_preflight)
ONLY = 'only these tiles: comma list of words in their labels, e.g. "Oaxaca,churros" (for re-checks after a fix)'
x = sp.add_parser('looks'); x.add_argument('page'); x.add_argument('out'); x.add_argument('--only', default='', help=ONLY); x.set_defaults(f=cmd_looks)
x = sp.add_parser('sketches'); x.add_argument('page'); x.add_argument('js'); x.add_argument('out'); x.add_argument('--no-ref', action='store_true', help='skip the side-by-side with Bobo'); x.set_defaults(f=cmd_sketches)
x = sp.add_parser('scenes'); x.add_argument('page'); x.add_argument('names', help='comma list, e.g. "Melbourne,Hanoi,Da Nang"'); x.add_argument('out'); x.add_argument('--no-ref', action='store_true', help='skip the side-by-side with Bobo'); x.set_defaults(f=cmd_scenes)
x = sp.add_parser('foods'); x.add_argument('page'); x.add_argument('out'); x.add_argument('--only', default='', help=ONLY); x.add_argument('--no-ref', action='store_true', help='skip the side-by-side with Bobo'); x.set_defaults(f=cmd_foods)
x = sp.add_parser('games', help='start all five games and show them'); x.add_argument('page'); x.add_argument('out'); x.add_argument('--at', default='', help='a moment in the trip, e.g. 2027-03-14T11:00:00-06:00'); x.set_defaults(f=cmd_games)
x = sp.add_parser('walk', help='the Preview walk-through as one picture'); x.add_argument('page'); x.add_argument('out'); x.set_defaults(f=cmd_walk)
x = sp.add_parser('setup', help='Step 0: preflight and a fresh copy of the base pet'); x.add_argument('work'); x.set_defaults(f=cmd_setup)
x = sp.add_parser('show', help='print one function, const or scene'); x.add_argument('page'); x.add_argument('names', help='comma list'); x.set_defaults(f=cmd_show)
x = sp.add_parser('review', help='Step 4: apply a part, check, render it beside Bobo'); x.add_argument('page'); x.add_argument('part', choices=['scenes', 'foods', 'looks']); x.add_argument('--edits', default=''); x.add_argument('--names', default='', help='scenes: comma list'); x.add_argument('--only', default='', help=ONLY); x.add_argument('--tz', required=True); x.add_argument('--home', required=True); x.set_defaults(f=cmd_review)
x = sp.add_parser('final', help='Step 6: icons, games, walk-through, review files and the full check'); x.add_argument('page'); x.add_argument('--tz', required=True); x.add_argument('--home', required=True); x.add_argument('--at', default=''); x.set_defaults(f=cmd_final)
x = sp.add_parser('icons'); x.add_argument('page'); x.add_argument('out_dir'); x.set_defaults(f=cmd_icons)
x = sp.add_parser('tripdata', help='write the trip data from a JSON plan', description=TRIPDATA_HELP, formatter_class=argparse.RawDescriptionHelpFormatter); x.add_argument('page'); x.add_argument('plan'); x.add_argument('--export', action='store_true', help='write plan from the pet instead'); x.add_argument('--edits', default='', help='an apply.py edits file to apply right after'); x.add_argument('--tz', default='', help='then run check --step 2 with this time zone'); x.add_argument('--home', default=''); x.set_defaults(f=cmd_tripdata)
x = sp.add_parser('check'); x.add_argument('page'); x.add_argument('--tz', required=True); x.add_argument('--home', default='Sydney', help='home scene name'); x.add_argument('--old', default=''); x.add_argument('--quiet', action='store_true', help='print only FAIL, WARN and the RESULT line'); x.add_argument('--step', type=int, default=0, help='2: in the trip data step, sum up the drawing still to do'); x.set_defaults(f=cmd_check)
a = ap.parse_args(); a.f(a)
