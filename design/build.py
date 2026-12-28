"""Draws the pictures in ../images. Text becomes outlines, so it looks the same everywhere.

Run once:   npm install --no-save @fontsource/hanken-grotesk simple-icons
            pip install fonttools brotli uharfbuzz
Then:       python3 build.py
"""
import io, os, re, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
MODS = os.environ.get('MODS', HERE + '/node_modules')
OUT = HERE + '/../images/'
_fonts = {}

def font(w):
    if w not in _fonts:
        f = TTFont(f'{MODS}/@fontsource/hanken-grotesk/files/hanken-grotesk-latin-{w}-normal.woff2')
        f.flavor = None
        b = io.BytesIO(); f.save(b)
        _fonts[w] = hb.Font(hb.Face(b.getvalue()))
    return _fonts[w]

def shape(s, size, w):
    f = font(w); b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(f, b)
    k = size / f.face.upem
    return f, b, k, sum(p.x_advance for p in b.glyph_positions) * k

def width(s, size, w=400): return shape(s, size, w)[3]

def T(s, x, y, size, w=400, fill='#000', a='start'):
    f, b, k, wd = shape(s, size, w)
    x -= {'start': 0, 'middle': wd / 2, 'end': wd}[a]
    d, n = [], lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')
    for g, p in zip(b.glyph_infos, b.glyph_positions):
        ox, oy = x + p.x_offset * k, y - p.y_offset * k
        pen = []
        df = hb.DrawFuncs()
        pt = lambda px, py: f'{n(ox + px * k)} {n(oy - py * k)}'
        df.set_move_to_func(lambda px, py, u: pen.append('M' + pt(px, py)))
        df.set_line_to_func(lambda px, py, u: pen.append('L' + pt(px, py)))
        df.set_quadratic_to_func(lambda a1, b1, px, py, u: pen.append('Q' + pt(a1, b1) + ' ' + pt(px, py)))
        df.set_cubic_to_func(lambda a1, b1, a2, b2, px, py, u: pen.append('C' + ' '.join((pt(a1, b1), pt(a2, b2), pt(px, py)))))
        df.set_close_path_func(lambda u: pen.append('Z'))
        f.draw_glyph(g.codepoint, df)
        d += pen; x += p.x_advance * k
    return f'<path fill="{fill}" d="{"".join(d)}"/>'

def lines(s, size, maxw, w=400):
    lines, cur = [], ''
    for word in s.split():
        t = (cur + ' ' + word).strip()
        if width(t, size, w) > maxw and cur: lines.append(cur); cur = word
        else: cur = t
    return lines + [cur]

def P(s, x, y, size, maxw, lh=1.38, w=400, fill='#000'):
    return ''.join(T(l, x, y + i * size * lh, size, w, fill) for i, l in enumerate(lines(s, size, maxw, w)))

def R(x, y, w, h, r=0, fill='#000', extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'
def C(x, y, r, fill, extra=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def D(d, fill='none', stroke='none', sw=0, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def G(body, x=0, y=0, s=1, extra=''): return f'<g transform="translate({x} {y}) scale({s})" {extra}>{body}</g>'

def corners(w, h, a, b, c, d):
    return f'M{a} 0H{w-b}A{b} {b} 0 0 1 {w} {b}V{h-c}A{c} {c} 0 0 1 {w-c} {h}H{d}A{d} {d} 0 0 1 0 {h-d}V{a}A{a} {a} 0 0 1 {a} 0Z'

def save(name, w, h, body, title, bg=None, r=28, gap=0, side=0, join=False, dx=0):
    """r is one radius, or four: top left, top right, bottom right, bottom left. gap and side add empty space below and to the right.
    join lets the background run past the straight edges, for pictures that touch."""
    r = r if isinstance(r, tuple) else (r,) * 4
    base = f'<defs><clipPath id="c"><path d="{corners(w, h, *r)}"/></clipPath></defs>'
    if join:
        a, c, d = r[0], r[2], r[3]
        x, X, y, Y = -9 * (not d and not a), w + 9 * (not c and not r[1]), -9 * (not a and not r[1]), h + 9 * (not gap and not c and not d)
        body = f'<path fill="{bg}" d="M{x+a} {y}H{X-r[1]}A{r[1]} {r[1]} 0 0 1 {X} {y+r[1]}V{Y-c}A{c} {c} 0 0 1 {X-c} {Y}H{x+d}A{d} {d} 0 0 1 {x} {Y-d}V{y+a}A{a} {a} 0 0 1 {x+a} {y}Z"/>' + body
        base = ''
    elif bg: body = f'<g clip-path="url(#c)">{R(0, 0, w, h, 0, bg)}{body}</g>'
    css = '<style>@media (prefers-reduced-motion:reduce){.m{display:none}}</style>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-dx} 0 {w+side} {h+gap}" width="{w+side}" height="{h+gap}"{" preserveAspectRatio=" + chr(34) + "none" + chr(34) if join else ""} role="img" aria-label="{title}">{css}{base if bg else ""}{body}</svg>'
    open(OUT + name + '.svg', 'w').write(svg)

INK = '#10142b'

# ---------- banner ----------
BLUE, SUN, CORAL, MINT, SKY = '#2743f5', '#ffc93c', '#ff6b57', '#7ff0c0', '#bcd0ff'

def mover(path, color, dur, begin=0):
    return f'<circle class="m" r="8" fill="{color}"><animateMotion dur="{dur}s" begin="{-begin}s" repeatCount="indefinite" path="{path}"/></circle>'

def browser():
    b = R(10, 14, 500, 330, 18, '#1630c4') + R(0, 0, 500, 330, 18, '#fff') + D('M0 40V18A18 18 0 0 1 18 0H482A18 18 0 0 1 500 18V40Z', '#e4e9ff')
    b += C(24, 20, 6, CORAL) + C(44, 20, 6, SUN) + C(64, 20, 6, '#35c78f')
    b += R(0, 40, 108, 290, 0, '#f3f5ff') + R(0, 318, 40, 12, 0, '#f3f5ff')
    b += R(20, 62, 68, 14, 7, BLUE) + ''.join(R(20, 96 + i * 28, w, 10, 5, '#c6cff5') for i, w in enumerate((56, 64, 44, 60)))
    b += R(132, 62, 130, 16, 8, INK)
    for i, h in enumerate((38, 62, 50, 84, 70, 104)):
        b += R(136 + i * 36, 200 - h, 24, h, 6, CORAL if i == 5 else '#9db2ff')
    b += C(420, 146, 50, SUN) + D('M420 146V96A50 50 0 0 1 468 160Z', BLUE) + C(420, 146, 24, '#fff')
    for i in range(3):
        y = 224 + i * 32
        b += R(132, y, 344, 24, 7, '#f3f5ff') + C(148, y + 12, 6, (MINT, SUN, MINT)[i]) + R(166, y + 8, (120, 90, 136)[i], 8, 4, '#aab6ea') + R(420, y + 8, 40, 8, 4, '#aab6ea')
    return b

def phone():
    b = R(8, 12, 196, 392, 34, '#1630c4') + R(0, 0, 196, 392, 34, INK) + R(9, 9, 178, 374, 26, '#fff')
    b += D('M9 35A26 26 0 0 1 35 9H161A26 26 0 0 1 187 35V158H9Z', CORAL)
    b += f'<g><clipPath id="ph"><rect x="9" y="9" width="178" height="149" rx="24"/></clipPath><g clip-path="url(#ph)">{C(142, 62, 24, SUN)}{D("M0 158C40 90 70 96 104 128S170 116 200 158Z", "#d9402f")}{D("M0 170C60 118 90 140 120 146S176 136 200 170Z", "#8f2331")}</g></g>'
    b += R(70, 18, 56, 14, 7, INK)
    b += R(26, 176, 110, 14, 7, INK) + R(26, 200, 140, 8, 4, '#c6cff5') + R(26, 216, 104, 8, 4, '#c6cff5')
    for i, c in enumerate((MINT, SKY)):
        b += R(26 + i * 74, 240, 66, 62, 14, c)
    b += D('M48 278V262M59 278V254M70 278V268', stroke=INK, sw=6) + D('M118 270L130 282L148 260', stroke=INK, sw=6)
    b += R(26, 322, 144, 38, 19, BLUE) + R(68, 337, 60, 8, 4, '#fff')
    return b

def server():
    b = R(8, 10, 210, 112, 16, '#1630c4') + R(0, 0, 210, 112, 16, INK)
    for i in range(2):
        y = 12 + i * 47
        b += R(12, y, 186, 41, 9, '#262c4f') + R(28, y + 16, (70, 48)[i], 9, 4.5, '#6573b8')
        b += C(150, y + 20.5, 6, MINT) + C(172, y + 20.5, 6, SUN)
    return b

def voice():
    b = D('M8 34A26 26 0 0 1 34 8H172A26 26 0 0 1 198 34V78A26 26 0 0 1 172 104H62L34 130V104A26 26 0 0 1 8 78Z', '#1630c4')
    b += D('M0 26A26 26 0 0 1 26 0H164A26 26 0 0 1 190 26V70A26 26 0 0 1 164 96H54L26 122V96A26 26 0 0 1 0 70Z', '#fff')
    b += D('M34 26C36 40 40 44 54 48C40 52 36 56 34 70C32 56 28 52 14 48C28 44 32 40 34 26Z', CORAL)
    for i, h in enumerate((18, 40, 56, 30, 48, 22, 36, 14)):
        b += f'<rect x="{68 + i * 13}" y="{48 - h / 2}" width="7" height="{h}" rx="3.5" fill="{BLUE}"><animate attributeName="height" values="{h};{h * .45:.0f};{h}" dur="{1 + i % 3 * .25}s" repeatCount="indefinite"/><animate attributeName="y" values="{48 - h / 2};{48 - h * .225:.0f};{48 - h / 2}" dur="{1 + i % 3 * .25}s" repeatCount="indefinite"/></rect>'
    return b

def scene():
    ls = (('M330 420V350', MINT, 1.6, 0), ('M440 476C520 476 500 430 550 400', SUN, 2, .6), ('M190 440C214 440 206 476 236 476', CORAL, 1.8, .3))
    b = browser() + ''.join(D(p, stroke='#fff', sw=4, extra='stroke-dasharray="2 14"') for p, *_ in ls) + ''.join(mover(*l) for l in ls)
    return b + G(server(), 236, 420) + G(phone(), 440, 60) + G(voice(), 0, 392)

STUDIO = '<polygon points="8,82 36,18 52,18 24,82" fill="#191714"/><polygon points="36,82 64,26 92,82 76,82 64,50 52,82" fill="#191714"/>'  # the Stroviq icon
def studio(x, y, k):
    return G(R(0, 0, 76, 76, 20, '#f9f7f2') + G(STUDIO, 11, 11, .54) + T('Stroviq, my software studio', 96, 32, 27, 700, '#fff') + T('stroviq.com', 96, 66, 27, 500, SUN), x, y, k)

def field(w, h):
    return C(w * .93, h * .02, h * .62, '#3350ff') + D(f'M0 {h}V{h*.86}C{w*.25} {h*.76} {w*.4} {h} {w*.62} {h}Z', '#1f39de')

NAME = ('Muhammad', 'Sheraz Sadiq')
LINE = 'I build mobile apps, web portals and AI agents, and the servers that run them.'
ALT = 'Muhammad Sheraz Sadiq, software engineer. ' + LINE + ' Stroviq, my software studio: stroviq.com'
b = field(1280, 640) + T('Software engineer', 62, 100, 27, 700, SUN) + T(NAME[0], 60, 188, 82, 800, '#fff') + T(NAME[1], 60, 272, 82, 800, '#fff')
b += P(LINE, 62, 338, 32, 480, 1.36, 400, '#e6ecff') + studio(62, 502, 1)
save('hero', 1280, 640, b + G(scene(), 612, 54, .98), ALT, BLUE)
b = field(720, 1160) + T('Software engineer', 50, 76, 34, 700, SUN) + T(NAME[0], 48, 170, 92, 800, '#fff') + T(NAME[1], 48, 264, 92, 800, '#fff')
b += P(LINE, 50, 336, 38, 620, 1.34, 400, '#e6ecff') + studio(50, 1026, 1.24)
save('hero-small', 720, 1160, b + G(scene(), 44, 474, .98), ALT, BLUE)

# ---------- Panelark ----------
MARK = '<path d="M14 24V3A21 21 0 0 1 35 24Z" fill="#FFC533"/><path d="M14 24H45A31 31 0 0 1 14 55Z" fill="#2F6BF2"/><path d="M14 38V55H0A17 17 0 0 1 14 38Z" fill="#39C3F2"/><path d="M37 24V15A9 9 0 0 1 55 15V24Z" fill="#FF5D73"/><path d="M55 14L64 19L55 24Z" fill="#FF9338"/><circle cx="46" cy="15.5" r="2.3" fill="#fff"/>'

def cloud(x, y, k): return G(D('M22 44A22 22 0 0 1 24 0A32 32 0 0 1 84 -8A26 26 0 0 1 112 44Z', '#fff'), x, y, k)

# Same movement as the Panelark flying-bird Lottie: the wing flips over its base line and the tail swings.
# Three beats, then a glide. Off for people who ask for less motion.
FLY = """<style>
.wing{transform-origin:14px 24px;animation:wing 4.6s ease-in-out infinite}
.tail{transform-origin:14px 46px;animation:tail 4.6s ease-in-out infinite}
.lift{animation:lift 4.6s ease-in-out infinite}
@keyframes wing{0%,14%,28%,42%,100%{transform:scaleY(1)}7%,21%,35%{transform:scaleY(-.7)}}
@keyframes tail{0%,7%,14%,21%,28%,35%,42%,100%{transform:rotate(0)}3.5%,17.5%,31.5%{transform:rotate(-8deg)}10.5%,24.5%,38.5%{transform:rotate(8deg)}}
@keyframes lift{0%,100%{transform:translateY(0)}42%{transform:translateY(-12px)}}
@media (prefers-reduced-motion:reduce){.wing,.tail,.lift{animation:none}}
</style>"""
LARK = ('<path class="tail" d="M14 38V55H0A17 17 0 0 1 14 38Z" fill="#39C3F2"/><path d="M14 24H45A31 31 0 0 1 14 55Z" fill="#2F6BF2"/>'
        '<path d="M37 24V15A9 9 0 0 1 55 15V24Z" fill="#FF5D73"/><path d="M55 14L64 19L55 24Z" fill="#FF9338"/><circle cx="46" cy="15.5" r="2.3" fill="#fff"/>'
        '<path class="wing" d="M14 24V3A21 21 0 0 1 35 24Z" fill="#FFC533"/>')

def delivery():
    """The lark brings a new panel to the phone. 640 wide, 400 high."""
    K, LINE_ = '#17181c', '#e6e3d9'
    panel = R(6, 8, 172, 104, 20, '#e3dfd2') + R(0, 0, 172, 104, 20, '#ff5d73') + C(38, 40, 18, '#ffc533') + R(70, 28, 78, 11, 5.5, '#fff') + R(70, 48, 50, 9, 4.5, '#ffb3bd') + R(20, 74, 132, 14, 7, '#fff')
    b = cloud(306, 34, .66) + cloud(292, 344, .76)
    b += G(D('M-6 378C60 400 118 372 104 322S30 276 44 200', stroke='#cfcabb', sw=5, extra='stroke-dasharray="1 14"'), 24)
    # phone, with a space waiting
    b += G(R(12, 16, 216, 392, 44, '#e3dfd2') + R(0, 0, 216, 392, 44, K) + R(10, 10, 196, 372, 35, '#fff') + R(76, 20, 64, 17, 8.5, K)
        + R(28, 58, 92, 16, 8, K) + C(178, 66, 11, LINE_)
        + f'<rect x="22" y="94" width="172" height="104" rx="20" fill="#fff1f3" stroke="#ff5d73" stroke-width="4" stroke-dasharray="2 11" stroke-linecap="round"><animate attributeName="stroke-dashoffset" values="0;-26" dur="2.4s" repeatCount="indefinite"/></rect>'
        + R(22, 214, 80, 72, 18, '#d9e6ff') + R(114, 214, 80, 72, 18, '#fff0c7') + R(22, 304, 172, 44, 22, '#2f6bf2') + R(76, 321, 64, 10, 5, '#fff'), 412, 4)
    # the lark and its panel
    bird = D('M218 72L156 190M218 72L280 190', stroke=K, sw=3.5) + G(LARK, 26, 14, 3) + G(panel, 132, 186)
    return FLY + b + f'<g transform="translate(24 4)"><g class="lift">{bird}</g></g>'

PA = 'Draw app screens on the web, press Publish, and the installed Android and iPhone app changes. No new store release.'
TOOLS = 'Kotlin Multiplatform, Compose, TypeScript, PostgreSQL'
PALT = 'Panelark. Open source. ' + PA + ' ' + TOOLS
TOP = (28, 28, 0, 0)
b = T('Panelark', 58, 142, 86, 800, '#17181c')
b += P(PA, 62, 206, 30, 480, 1.4, 400, '#3b3d46') + T('Open source', 62, 446, 24, 700, '#2f6bf2')
save('panelark-fly', 1280, 480, b + G(delivery(), 580, 44, 1.02), PALT, '#f6f4ec', TOP, join=True)
b = T('Panelark', 46, 124, 96, 800, '#17181c')
b += P(PA, 50, 190, 36, 620, 1.36, 400, '#3b3d46') + T('Open source', 50, 410, 32, 700, '#2f6bf2')
save('panelark-fly-small', 720, 880, b + G(delivery(), 38, 446, 1), PALT, '#f6f4ec', gap=14)
OUTA = lambda x, y, c, k=1: G(D('M0 14L14 0M3 0H14V11', stroke=c, sw=3.4), x, y, k)
for name, label, short, w, x in (('panelark-editor', 'Web editor and server', 'Web editor', 474, 62), ('panelark-library', 'Kotlin library for the app', 'Kotlin library', 806, 0)):
    b = T(label, x, 32, 28, 700, '#17181c') + OUTA(x + width(label, 28, 700) + 14, 14, '#17181c', 1.2)
    save(name, w, 84, b, label, '#f6f4ec', (0, 0, 0, 28) if x else (0, 0, 28, 0), join=True)
    for th, c in (('light', INK), ('dark', '#f0f3ff')):
        save(f'{name}-small-{th}', w, 110, T(short, 0, 76, 54, 700, c) + OUTA(width(short, 54, 700) + 22, 42, c, 2.1), label)

# ---------- cards ----------
# Each card has a computer version and a phone version. Every row is 1594 wide and one height, so the cards line up as a bento grid.
def card(name, title, text, short, tag, bg, art, w, place, ink=INK, soft=None, tagc=None, link=False, last=False):
    k, dx = place
    side = 0 if last else 18
    b = G(art, dx, round(640 - 560 * k, 1), k) + T(title, 38, 80, 50, 800, ink) + P(text, 39, 130, 28, w - 74, 1.36, 400, soft or ink)
    b += T(tag, 39, 130 + 38 * len(lines(text, 28, w - 74)) + 8, 24, 700, tagc or ink) + (OUTA(w - 62, 45, ink, 1.6) if link else '')
    save(name, w, 640, b, f'{title}. {text} {tag}', bg, gap=18, side=side)
    n = len(lines(title, 66, w - 60, 800))
    b = G(art, dx, round(900 - 560 * k, 1), k) + P(title, 36, 100, 66, w - 60, 1.1, 800, ink) + P(short, 38, 100 + n * 73, 54, w - 66, 1.2, 400, soft or ink)
    save(name + '-small', w, 900, b, f'{title}. {text} {tag}', bg, r=50, gap=18, side=side)

# DermaScan
skin = '<clipPath id="s"><rect x="236" y="262" width="236" height="330" rx="26"/></clipPath>'
a = C(560, 560, 250, '#ffa58a') + R(236, 262, 250, 330, 38, '#b8412c') + R(224, 250, 248, 340, 38, INK) + f'{skin}<g clip-path="url(#s)">'
a += R(236, 262, 236, 330, 0, '#f3c3a2') + D('M236 420C300 380 380 470 472 410V600H236Z', '#eab28e') + D('M330 372C346 350 384 354 390 382C394 408 362 424 342 412C324 402 322 386 330 372Z', '#7d3f2c') + D('M346 380C354 370 372 374 372 388C370 400 352 400 346 392Z', '#5b2a1e')
a += ''.join(C(x, y, 4, '#d3936f') for x, y in ((276, 330), (430, 470), (290, 470), (436, 320), (400, 510))) + '</g>'
a += D('M290 356V326H320M392 326H422V356M422 418V448H392M320 448H290V418', stroke='#fff', sw=7)
a += '<rect class="m" x="292" y="332" width="128" height="4" rx="2" fill="#fff"><animate attributeName="y" values="332;438;332" dur="3.4s" repeatCount="indefinite"/></rect>'
a += R(420, 366, 180, 96, 20, '#fff') + C(450, 398, 12, '#2f9e62') + D('M444 398L449 403L457 393', stroke='#fff', sw=4) + R(474, 392, 92, 12, 6, INK) + R(440, 428, 136, 10, 5, '#ffd9cd') + R(440, 428, 96, 10, 5, '#e2553c')
card('dermascan', 'DermaScan', 'Photograph a skin condition. A neural network reads it, then a chatbot explains.', 'Checks skin photos with AI', 'Final year project', '#ff8d6d', a, 846, (1.25, 40), link=True)

# Sibolab
a = D('M0 560V470H640V560Z', '#0a4b50')
def tube(x, lv, c): return R(x, 262, 46, 200, 23, '#d9f3ee') + D(f'M{x} {lv}H{x+46}V439A23 23 0 0 1 {x} 439Z', c) + R(x - 5, 250, 56, 24, 8, '#fff') + R(x + 10, lv + 14, 6, 60, 3, '#ffffff88')
a += ''.join(tube(48 + i * 72, v, c) for i, (v, c) in enumerate(((388, '#ffc93c'), (346, '#ff9b52'), (308, '#ff6b57'), (362, '#ffc93c')))) + R(28, 402, 304, 26, 8, '#083c40') + R(28, 450, 304, 20, 6, '#083c40')
a += R(382, 252, 224, 260, 14, '#083c40') + R(372, 242, 224, 260, 14, '#fff') + R(394, 266, 110, 14, 7, INK) + R(394, 290, 72, 9, 4.5, '#b9d5d3')
a += D('M394 424H574M394 390H574M394 356H574', stroke='#dcebea', sw=3) + D('M396 416C430 412 440 402 462 372S500 326 520 342S552 392 572 398', stroke='#ff6b57', sw=7) + ''.join(C(x, y, 8, '#0f6a70') for x, y in ((396, 416), (462, 372), (520, 342), (572, 398)))
a += R(394, 446, 120, 9, 4.5, '#b9d5d3') + R(394, 466, 160, 9, 4.5, '#b9d5d3')
card('sibolab', 'Sibolab Portal', 'Runs a breath test lab: orders come in, kits ship, and reports go out to patients.', 'Runs a breath test lab', 'Client work', '#0f6a70', a, 730, (1.141, 0), '#fff', '#dff3f1', '#ffc93c', last=True)

# SIBO Balance
a = D('M0 560V478H640V560Z', '#eda90f') + R(0, 470, 640, 14, 0, INK) + ''.join(C(40 + i * 80, 498, 15, INK) + C(40 + i * 80, 498, 6, '#ffc93c') for i in range(8))
def box(x, y, s):
    return G(D('M0 40L70 0H230L160 40Z', '#f0c79a') + R(0, 40, 160, 130, 0, '#d99a5e') + D('M160 40L230 0V130L160 170Z', '#b87840') + D('M62 40L132 0H160L92 40V92H62Z', '#fff3dc') + R(18, 108, 74, 46, 4, '#fff') + ''.join(R(26 + i * 9, 116, (3, 5, 2, 4, 3, 5)[i], 22, 0, INK) for i in range(6)) + R(26, 143, 40, 5, 2, '#b9b9b9'), x, y, s)
a += box(34, 300, 1) + box(420, 334, .8)
a += R(296, 262, 98, 64, 18, '#fff') + D('M322 326L330 346L350 326Z', '#fff') + D('M324 294L338 308L366 280', stroke='#2743f5', sw=8)
a += D('M282 420H396', stroke=INK, sw=6, extra='stroke-dasharray="1 16"') + D('M388 406L404 420L388 434', stroke=INK, sw=6)
card('sibo-balance', 'SIBO Balance Portal', 'Shop orders arrive by themselves, labels print, and every step sends its own email.', 'Shop orders in, parcels out', 'Client work', '#ffc93c', a, 700, (1.094, 0))

# Nimbuss
a = C(520, 270, 38, '#ffe6a3') + ''.join(C(x, y, r, '#8e9ce0') for x, y, r in ((420, 236, 3), (470, 300, 2.5), (600, 330, 3), (60, 262, 3), (190, 246, 2.5), (330, 262, 3)))
a += D('M0 372C80 330 150 344 230 362S420 316 520 350S610 344 640 336V560H0Z', '#222d5c') + D('M0 404H640V560H0Z', '#2b386f')
a += D('M296 404H344L560 560H80Z', '#141a36') + ''.join(D(f'M{320-w} {y}H{320+w}L{320+w*1.3:.0f} {y+h}H{320-w*1.3:.0f}Z', '#ffc93c') for y, h, w in ((414, 14, 2.4), (440, 20, 4), (474, 28, 6)))
a += G(D('M18 40L34 8Q38 0 48 0H112Q122 0 126 8L142 40Z', '#ff8d6d') + D('M34 38L46 12H114L126 38Z', '#141a36') + R(0, 36, 160, 56, 16, '#ff6b57') + R(14, 84, 28, 26, 7, '#0c1024') + R(118, 84, 28, 26, 7, '#0c1024') + R(12, 52, 32, 14, 7, '#ffe6a3') + R(116, 52, 32, 14, 7, '#ffe6a3') + R(58, 60, 44, 16, 4, '#fff'), 352, 414, .92)
hr = 'M0 318H150L172 318L188 272L212 366L232 296L246 318H640'
a += D(hr, stroke='#7ff0c0', sw=6) + mover(hr, '#fff', 3.4)
card('nimbuss', 'Nimbuss', 'Watches a driver’s health and activity through the day, so long shifts stay safe.', 'Driver health, live', 'Android and iPhone', '#182046', a, 519, (.95, -60), '#fff', '#d5dcfb', '#7ff0c0')

# Companion Plus
def sheet(x, y, c, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot})">{R(6, 8, 128, 160, 14, "#a992e8")}{R(0, 0, 128, 160, 14, "#fff")}{R(16, 18, 34, 34, 10, c)}{D("M33 26V44M24 35H42", stroke="#fff", sw=6)}{R(60, 24, 50, 9, 4.5, INK)}{R(60, 40, 34, 7, 3.5, "#cfc4ee")}' + ''.join(R(16, 70 + i * 22, w, 8, 4, '#cfc4ee') for i, w in enumerate((96, 78, 90, 54))) + '</g>'
a = C(90, 590, 220, '#cdbcff')
paths = ('M196 300C270 300 260 380 330 380', 'M196 460C270 460 260 380 330 380')
a += ''.join(D(p, stroke='#6a49d8', sw=5) for p in paths) + mover(paths[0], '#ff6b57', 2.4) + mover(paths[1], '#2743f5', 2.4, .8)
a += sheet(52, 232, '#ff6b57', -5) + sheet(74, 352, '#2743f5', 4)
a += R(340, 246, 250, 268, 26, '#a992e8') + R(330, 236, 250, 268, 26, INK) + R(342, 248, 226, 244, 18, '#fff') + C(384, 292, 24, '#ffc93c') + C(384, 285, 9, INK) + D('M368 308A16 14 0 0 1 400 308Z', INK) + R(420, 276, 110, 13, 6.5, INK) + R(420, 298, 74, 9, 4.5, '#cfc4ee')
a += R(360, 334, 92, 62, 14, '#ffe0da') + R(460, 334, 92, 62, 14, '#dfe6ff') + D('M374 368H390L398 350L410 384L418 368H438', stroke='#e2553c', sw=5) + D('M478 382V366M498 382V350M518 382V360M536 382V356', stroke='#2743f5', sw=7) + R(360, 414, 192, 9, 4.5, '#cfc4ee') + R(360, 434, 150, 9, 4.5, '#cfc4ee') + R(360, 456, 100, 22, 11, '#6a49d8')
card('companion-plus', 'Companion Plus', 'One app for doctors and patients that joins records from several hospital systems.', 'Shared patient records', 'Android', '#e4daff', a, 519, (.84, -14), tagc='#5533c4')

# IPFS blockchain
N = [(320, 300), (92, 352), (548, 352), (150, 486), (490, 486)]
edges = [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (1, 4), (2, 3), (0, 3), (0, 4)]
a = C(600, 200, 170, '#a9ecc9') + ''.join(D(f'M{N[i][0]} {N[i][1]}L{N[j][0]} {N[j][1]}', stroke='#5fbf92', sw=4) for i, j in edges)
def cube(x, y, s, c, l, r): return G(D('M0 -50L44 -25L0 0L-44 -25Z', l) + D('M-44 -25L0 0V50L-44 25Z', c) + D('M44 -25L0 0V50L44 25Z', r), x, y, s)
cs = (('#2743f5', '#8ea2ff', '#1a2fb8'), ('#ff6b57', '#ffb0a3', '#c94333'), ('#ffc93c', '#ffe59b', '#d99c10'), ('#0f6a70', '#57b3b3', '#0a4b50'), ('#6a49d8', '#b6a1f7', '#4a2fa8'))
a += ''.join(mover(f'M{N[i][0]} {N[i][1]}L{N[j][0]} {N[j][1]}', INK, 2.8, k * .5) for k, (i, j) in enumerate(((0, 4), (1, 3), (2, 3)))) + ''.join(cube(x, y, (1.0, .86, .86, .8, .8)[i], *cs[i]) for i, (x, y) in enumerate(N))
card('ipfs-blockchain', 'IPFS Blockchain', 'Computers on a private network run a job and mine the result into a block.', 'Peers mine shared work', 'Open source, in Go', '#c5f5dc', a, 519, (.86, -16), tagc='#0b6b45', link=True, last=True)

# ---------- three small apps in one card, cut in three so each part has its own link ----------
HEAD = 'Small Android apps'
SUB = 'Written in Kotlin, each with an APK you can install and try today.'
ROSE = '#ffd9e0'
ICONS = {
    'healthify': ('Healthify', 'Charts your daily health habits', 'Health', '#ff6b57', D('M14 52H34L44 26L60 78L70 52H90', stroke='#fff', sw=8)),
    'synote': ('Synote', 'Keeps your notes in sync', 'Notes', '#2743f5', R(28, 22, 48, 60, 8, '#fff') + R(37, 36, 30, 6, 3, '#2743f5') + R(37, 49, 30, 6, 3, '#2743f5') + R(37, 62, 18, 6, 3, '#2743f5')),
    'artico': ('Artico', 'Saves articles to read offline', 'Reading', '#ffc93c', D('M32 22H72V84L52 68L32 84Z', INK))}
for i, (k, (t, d, sh, c, ic)) in enumerate(ICONS.items()):
    x = (32, 18, 4)[i]
    b = G(T(HEAD, 38, 80, 50, 800, INK) + P(SUB, 39, 130, 28, 800, 1.36, 400, INK), -292 * i)
    b += R(x, 244, 256, 358, 26, '#fff') + G(R(0, 0, 104, 104, 28, c) + ic, x + 24, 270, 1.35) + T(t, x + 24, 466, 36, 800, INK) + P(d, x + 24, 508, 26, 220, 1.3, 400, '#4a4f68')
    save('app-' + k, 292, 640, b, f'{t}. {d}', ROSE, (28 * (i == 0), 28 * (i == 2), 28 * (i == 2), 28 * (i == 0)), 18, join=True)
    b = G(R(0, 0, 104, 104, 28, c) + ic, 45, 300, 1.8) + T(t, 138.7, 590, 54, 800, INK, 'middle')  # phone: three tiles of their own
    save('app-' + k + '-small', 277.4, 900, b, f'{t}. {d}', ROSE, r=50, gap=18, side=14.6, dx=i * 7.3)

# ---------- buttons and tools, for light and dark pages ----------
THEMES = {'light': (INK, '#59607a', BLUE, '#fff', '#f1f4ff', '#dde4ff'), 'dark': ('#f0f3ff', '#9aa4c4', SUN, INK, '#161c33', '#262f52')}
def icon(slug, x, y, s, fill):
    if slug == 'cloud': d = 'M7 19A5 5 0 0 1 6.4 9A6.5 6.5 0 0 1 18.7 10.2A4.5 4.5 0 0 1 18.5 19Z'
    elif slug == 'dotnet': return T('C#', x + s / 2, y + s * .76, s * .78, 800, fill, 'middle')
    else: d = re.search(r' d="([^"]+)"', open(f'{MODS}/simple-icons/icons/{slug}.svg').read())[1]
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({s/24:.3f})" fill="{fill}" d="{d}"/>'
STACK = [('Mobile', '#ff8d6d', 'Kotlin:kotlin Compose:jetpackcompose Flutter:flutter Swift:swift'),
         ('Web', '#8fb0ff', 'React:react TypeScript:typescript Vite:vite JavaScript:javascript'),
         ('Server', '#7ff0c0', 'Node.js:nodedotjs FastAPI:fastapi .NET:dotnet Go:go'),
         ('AI', '#c9b6ff', 'Python:python TensorFlow:tensorflow LiveKit:livekit n8n:n8n'),
         ('Data', '#ffc93c', 'PostgreSQL:postgresql MongoDB:mongodb Firebase:firebase Room:sqlite'),
         ('Cloud and tools', '#8fe3f5', 'AWS:cloud Docker:docker Git:git Shopify:shopify')]
TALT = 'Tools. ' + '. '.join(g + ': ' + ', '.join(i.split(':')[0] for i in l.split()) for g, _, l in STACK)
for th, (ink, soft, acc, on, tile, line) in THEMES.items():
    for name, label, main in (('email', 'Email me', True), ('linkedin', 'LinkedIn', False), ('stroviq', 'stroviq.com', False)):
        w = round(width(label, 30, 700)) + 72
        b = R(2, 2, w - 4, 68, 34, acc if main else 'none', '' if main else f'stroke="{ink}" stroke-width="3"') + T(label, w / 2, 46, 30, 700, on if main else ink, 'middle')
        save(f'{name}-{th}', w, 72, b, label)
    # computer: three across, tools in two columns. phone: two across, tools in one column.
    b = ''
    for n, (g, c, l) in enumerate(STACK):
        h = 254
        t = R(1, 1, 411, h - 2, 26, tile, f'stroke="{line}" stroke-width="2"') + T(g, 32, 58, 32, 800, ink)
        for i, it in enumerate(l.split()):
            nm, sl = it.split(':'); x, y = 32 + i % 2 * 190, 88 + i // 2 * 72
            t += R(x, y, 50, 50, 14, c) + icon(sl, x + 11, y + 11, 28, INK) + T(nm, x + 61, y + 33, 22, 500, ink)
        b += G(t, n % 3 * 433.5, n // 3 * (h + 20))
    save(f'tools-{th}', 1280, 528, b, TALT)
    b = ''
    for n, (g, c, l) in enumerate(STACK):
        h = (414, 414, 414)[n // 2]
        t = R(1, 1, 348, h - 2, 30, tile, f'stroke="{line}" stroke-width="2"') + T(g, 30, 66, 38, 800, ink)
        for i, it in enumerate(l.split()):
            nm, sl = it.split(':'); y = 98 + i * 76
            t += R(30, y, 58, 58, 16, c) + icon(sl, 43, y + 13, 32, INK) + T(nm, 104, y + 41, 33, 500, ink)
        b += G(t, n % 2 * 370, n // 2 * (h + 20))
    save(f'tools-small-{th}', 720, 1282, b, TALT)

# ---------- education ----------
def campus():
    b = C(410, 96, 46, SUN) + D('M-60 330C40 270 120 300 220 290S440 262 620 330Z', '#1a2fb8')
    b += R(20, 196, 440, 134, 0, '#dbe4ff') + ''.join(R(40 + i * 46, y, 26, 34, 4, '#8ea2ff') for i in (0, 1, 7, 8) for y in (214, 266))
    b += R(130, 168, 220, 162, 0, '#fff') + D('M112 168L240 92L368 168Z', '#fff') + D('M150 160L240 106L330 160Z', '#dbe4ff') + C(240, 140, 13, CORAL)
    b += ''.join(R(148 + i * 46, 184, 20, 130, 4, '#bcd0ff') for i in (0, 1, 3, 4)) + R(218, 232, 44, 82, 22, INK) + R(218, 280, 44, 40, 0, INK)
    b += R(118, 314, 244, 16, 0, '#8ea2ff')
    cap = D('M0 34L88 0L176 34L88 68Z', INK) + D('M40 54V92C60 112 116 112 136 92V54L88 72Z', '#262c4f') + D('M88 34L158 48V96', stroke=SUN, sw=6) + C(158, 102, 10, SUN)
    return b + G(cap, 396, 196, 1.02, '')
def medal(x, y, k=1):
    return G(D('M-14 14L-22 50L0 38L22 50L14 14Z', CORAL) + C(0, 0, 26, SUN) + D('M0 -14L4.4 -5L14 -4L7 3L8.600 13L0 8L-8.600 13L-7 3L-14 -4L-4.4 -5Z', '#fff'), x, y, k)
E1, E2, E3 = 'BS in Computer Science', 'National University of Computer and Emerging Sciences (NUCES), Pakistan', 'Dean’s List, twice'
b = field(1280, 380) + T(E1, 60, 100, 54, 800, '#fff') + P(E2, 62, 156, 29, 520, 1.38, 400, '#e6ecff') + medal(90, 286) + medal(142, 286) + T(E3, 192, 300, 29, 700, SUN)
save('education', 1280, 380, b + G(campus(), 660, 44, 1.02), f'{E1}. {E2}. {E3}', BLUE)
b = field(720, 800) + T(E1, 48, 104, 57, 800, '#fff') + P(E2, 50, 168, 38, 620, 1.34, 400, '#e6ecff') + medal(84, 330, 1.2) + medal(148, 330, 1.2) + T(E3, 204, 346, 38, 700, SUN)
save('education-small', 720, 800, b + G(campus(), 44, 432, 1.115), f'{E1}. {E2}. {E3}', BLUE)
