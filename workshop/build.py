"""Turn workshop/pages/*.dc.html (Claude Design pages) into the static site in the repo root.
Run: python3 workshop/build.py   (from anywhere)"""
import re, json, os, shutil, html
from html.parser import HTMLParser

HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
SRC = HERE + 'pages/'
OUT = os.path.dirname(HERE.rstrip('/')) + '/'   # repo root = the live website
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}
ATTR_RE = re.compile(r'''([^\s=/>"']+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?''')

EXT = {}
for l in open(HERE + 'tools/assets.txt'):
    i, h, t = l.split(); EXT[i] = t

def page_name(f):
    n = f.replace('.dc.html', '')
    return 'index.html' if n == 'Home' else n + '.html'

def fix_urls(s):
    s = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'img/%s.%s' % (m.group(1), EXT[m.group(1)]), s)
    s = re.sub(r'\b([A-Z][A-Za-z0-9-]*)\.dc\.html', lambda m: page_name(m.group(1) + '.dc.html'), s)
    return s

class P(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = []; self.stack = [self.root]
    def _attrs(self):
        raw = self.get_starttag_text()
        body = re.sub(r'^<\s*[^\s/>]+', '', raw).rstrip('>').rstrip('/')
        out = []
        for m in ATTR_RE.finditer(body):
            k = m.group(1)
            v = m.group(2) if m.group(2) is not None else m.group(3) if m.group(3) is not None else m.group(4)
            out.append([k, html.unescape(v) if v is not None else None])
        return out
    def handle_starttag(self, tag, attrs):
        tagname = re.match(r'<\s*([^\s/>]+)', self.get_starttag_text()).group(1)
        node = [tagname, self._attrs(), []]
        self.stack[-1].append(node)
        if tag not in VOID: self.stack.append(node[2])
    def handle_startendtag(self, tag, attrs):
        tagname = re.match(r'<\s*([^\s/>]+)', self.get_starttag_text()).group(1)
        self.stack[-1].append([tagname, self._attrs(), []])
    def handle_endtag(self, tag):
        if tag in VOID: return
        if len(self.stack) > 1: self.stack.pop()
    def handle_data(self, d):
        if d: self.stack[-1].append(d)

def squeeze(nodes):
    out = []
    for n in nodes:
        if isinstance(n, str):
            if n.strip() == '' and '\n' in n: n = ' ' if out and not isinstance(out[-1], str) else ''
            if not n: continue
            out.append(n)
        else:
            n[2] = squeeze(n[2]); out.append(n)
    return out

SITE = 'https://fith-g1ggle.github.io/giggles-tech-demo/'
# One plain sentence per page for Google and link previews. Keep app claims out: the boxes aren't Google certified.
DESC = {
 'Home': 'Amiko Android boxes, Linux boxes and streaming sticks, with free tracked UK delivery and 30 days to change your mind.',
 'Shop': 'Every Amiko box and stick we sell. Filter by type, system, price and features.',
 'Accessories': 'Spare Amiko remotes, HDMI and Ethernet cables, and UK power supplies.',
 'Compare': 'Put up to four Amiko boxes side by side: storage, Wi-Fi, remotes, ports and price.',
 'About': 'Who Amiko are, what their boxes do, and what they don’t.',
 'Setup': 'Step-by-step setup guides for each Amiko box, and fixes for common problems.',
 'Help': 'Delivery, returns, warranty and how to contact Giggle’s Tech.',
 'Product': 'Amiko A14 Green: Android 14, 4K HDR10+, 16 GB, IR extender and a remote that learns your TV’s buttons.',
 'Product-A14Plus': 'Amiko A14 Green+: Android 14, 32 GB and a backlit Bluetooth voice remote. See how it differs from the A14 Green.',
 'Product-A14Pulse': 'Amiko A14 Pulse: Android 14, Wi-Fi 6, 8 GB, and an AV socket for older TVs.',
 'Product-A11': 'Amiko A11 Blu: LED clock, backlit voice remote, Gigabit Ethernet and USB 3.0. Runs Android 11.',
 'Product-A11Link': 'Amiko A11 Link: a 4K HDMI stick with Android 11 and a Bluetooth voice remote.',
 'Product-Mira': 'Amiko Mira X-5200 BT: a 4K box that runs Linux, with a backlit remote.',
}
RUNTIME_FILES = ['morphdom.min.js', 'gt-runtime.js']

def convert(f):
    s = open(SRC + f, encoding='utf-8').read()
    s = fix_urls(s)
    title = re.search(r'<title>(.*?)</title>', s, re.S).group(1)
    helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S)
    head_extra = helmet.group(1) if helmet else ''
    body = re.search(r'<x-dc>(.*?)</x-dc>', s, re.S).group(1)
    if helmet: body = body.replace(helmet.group(0), '')
    p = P(); p.feed(body); p.close()
    tree = squeeze(p.root)
    m = re.search(r'<script type="text/x-dc"[^>]*data-props=\'([^\']*)\'[^>]*>(.*?)</script>', s, re.S)
    props = {}
    logic = ''
    if m:
        pd = json.loads(m.group(1))
        for k, v in pd.items():
            if k.startswith('$'): continue
            props[k] = v.get('default') if isinstance(v, dict) else v
        logic = m.group(2)
    else:
        m2 = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S)
        if m2: logic = m2.group(1)
    name = f.replace('.dc.html', '')
    d = html.escape(DESC.get(name, ''))
    meta = f'<meta name="description" content="{d}">\n<meta property="og:description" content="{d}">\n' if d else ''
    meta += f'<meta property="og:title" content="{title} | Giggle\'s Tech">\n<meta property="og:type" content="website">\n<meta property="og:url" content="{SITE}{page_name(f)}">\n<meta property="og:image" content="{SITE}img/share.png">\n<meta name="twitter:card" content="summary_large_image">'
    tj = json.dumps(tree, ensure_ascii=False).replace('</', '<\\/')
    lj = logic.replace('</script', '<\\/script')
    out = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<title>{title} | Giggle's Tech (demo)</title>
{meta}
<link rel="icon" href="favicon.svg" type="image/svg+xml">
{head_extra}
<style>html,body{{margin:0}} #gt-root{{min-height:100vh}}</style>
</head>
<body>
<div id="gt-root"></div>
<script type="application/json" id="gt-template">{tj}</script>
<script type="application/json" id="gt-props">{json.dumps(props)}</script>
<script type="text/plain" id="gt-logic">{lj}</script>
<script src="morphdom.min.js"></script>
<script src="gt-runtime.js"></script>
</body>
</html>
'''
    open(OUT + page_name(f), 'w', encoding='utf-8').write(out)
    return page_name(f)

os.makedirs(OUT, exist_ok=True)
names = [convert(f) for f in sorted(os.listdir(SRC)) if f.endswith('.dc.html')]
shutil.copy(HERE + 'morphdom.min.js', OUT + 'morphdom.min.js')
shutil.copy(HERE + 'gt-runtime.js', OUT + 'gt-runtime.js')
open(OUT + 'favicon.svg', 'w').write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><rect width="36" height="36" rx="5" fill="#000000"/><path d="M26 11.5A10 10 0 1 0 27.5 22H19" fill="none" stroke="#FF5A1F" stroke-width="4.5" stroke-linecap="square"/><path d="M7 29L29 7" stroke="#000000" stroke-width="2.5"/></svg>')
shutil.copy(OUT + 'NotFound.html', OUT + '404.html')
open(OUT + '.nojekyll', 'w').write('')
print(names)
