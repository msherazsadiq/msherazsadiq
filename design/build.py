"""Draws the pictures in ../assets. Text becomes outlines, so it looks the same everywhere.

Run once:   npm install --no-save @fontsource/hanken-grotesk simple-icons
            pip install fonttools brotli uharfbuzz
Then:       python3 build.py
"""
import io, os, re, sys
import uharfbuzz as hb
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
MODS = os.environ.get('MODS', HERE + '/node_modules')
OUT = HERE + '/../assets/'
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

def P(s, x, y, size, maxw, lh=1.38, w=400, fill='#000'):
    lines, cur = [], ''
    for word in s.split():
        t = (cur + ' ' + word).strip()
        if width(t, size, w) > maxw and cur: lines.append(cur); cur = word
        else: cur = t
    lines.append(cur)
    return ''.join(T(l, x, y + i * size * lh, size, w, fill) for i, l in enumerate(lines))

def R(x, y, w, h, r=0, fill='#000', extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>'
def C(x, y, r, fill, extra=''): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>'
def D(d, fill='none', stroke='none', sw=0, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def G(body, x=0, y=0, s=1, extra=''): return f'<g transform="translate({x} {y}) scale({s})" {extra}>{body}</g>'

def save(name, w, h, body, title, bg=None, r=28, gap=0):
    base = f'<defs><clipPath id="c"><rect width="{w}" height="{h}" rx="{r}"/></clipPath></defs>'
    if bg: body = f'<g clip-path="url(#c)">{R(0, 0, w, h, 0, bg)}{body}</g>'
    css = '<style>@media (prefers-reduced-motion:reduce){.m{display:none}}</style>'
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+gap}" width="{w}" height="{h+gap}" role="img" aria-label="{title}">{css}{base if bg else ""}{body}</svg>'
    open(OUT + name + '.svg', 'w').write(svg)

INK = '#10142b'

# ---------- banner ----------
BLUE, SUN, CORAL, MINT, SKY = '#2743f5', '#ffc93c', '#ff6b57', '#7ff0c0', '#bcd0ff'

def mover(path, color, dur, begin=0):
    return f'<circle class="m" r="8" fill="{color}"><animateMotion dur="{dur}s" begin="{begin}s" repeatCount="indefinite" path="{path}"/></circle>'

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

def scene():
    a, c = 'M210 476C130 476 96 440 96 352', 'M420 476C520 476 500 420 560 380'
    lines = D(a, stroke='#fff', sw=4, extra='stroke-dasharray="2 14"') + D(c, stroke='#fff', sw=4, extra='stroke-dasharray="2 14"')
    return browser() + lines + mover(a, MINT, 2.6) + mover(c, SUN, 2.2, .6) + G(server(), 210, 420) + G(phone(), 440, 60)

def field(w, h):
    return C(w * .93, h * .02, h * .62, '#3350ff') + D(f'M0 {h}V{h*.86}C{w*.25} {h*.76} {w*.4} {h} {w*.62} {h}Z', '#1f39de')

NAME = ('Muhammad', 'Sheraz Sadiq')
LINE = 'I build mobile apps, the web portals beside them, and the servers behind both.'
ALT = 'Muhammad Sheraz Sadiq, software engineer. ' + LINE
b = field(1280, 600) + T(NAME[0], 60, 190, 82, 800, '#fff') + T(NAME[1], 60, 274, 82, 800, '#fff')
b += P(LINE, 62, 344, 32, 470, 1.36, 400, '#e6ecff') + T('Software engineer', 62, 508, 28, 700, SUN)
save('hero', 1280, 600, b + G(scene(), 608, 34, .98), ALT, BLUE)
b = field(720, 1000) + T(NAME[0], 48, 126, 92, 800, '#fff') + T(NAME[1], 48, 220, 92, 800, '#fff')
b += P(LINE, 50, 294, 38, 620, 1.34, 400, '#e6ecff')
save('hero-small', 720, 1000, b + G(scene(), 44, 440, .98), ALT, BLUE)

# ---------- Panelark ----------
MARK = '<path d="M14 24V3A21 21 0 0 1 35 24Z" fill="#FFC533"/><path d="M14 24H45A31 31 0 0 1 14 55Z" fill="#2F6BF2"/><path d="M14 38V55H0A17 17 0 0 1 14 38Z" fill="#39C3F2"/><path d="M37 24V15A9 9 0 0 1 55 15V24Z" fill="#FF5D73"/><path d="M55 14L64 19L55 24Z" fill="#FF9338"/><circle cx="46" cy="15.5" r="2.3" fill="#fff"/>'

def mini(kind):
    b = R(6, 9, 150, 290, 24, '#e3e0d6') + R(0, 0, 150, 290, 24, '#17181c') + R(7, 7, 136, 276, 18, '#fff')
    if kind == 0:
        b += R(20, 28, 74, 12, 6, '#17181c')
        for i in range(4):
            x, y = 20 + (i % 2) * 58, 56 + (i // 2) * 82
            b += R(x, y, 52, 60, 12, ('#fff0c7', '#dce8ff', '#ffe0e4', '#d8f3fd')[i]) + R(x, y + 66, 34, 6, 3, '#b9bbc4')
            cx = x + 26
            b += D(f'M{cx} {y+42}C{cx-18} {y+34} {cx-14} {y+14} {cx-10} {y+12}C{cx-2} {y+18} {cx} {y+28} {cx} {y+42}C{cx} {y+26} {cx+6} {y+16} {cx+12} {y+14}C{cx+18} {y+30} {cx+10} {y+38} {cx} {y+42}Z', '#2f9e62') + R(cx - 9, y + 40, 18, 12, 3, '#ff9338')
        b += R(20, 236, 110, 30, 15, '#2f6bf2')
    if kind == 1:
        b += R(20, 24, 110, 120, 16, '#fff0c7')
        b += D('M75 112C38 96 42 56 52 48C68 58 75 80 75 112C75 74 88 56 102 50C114 82 98 104 75 112Z', '#2f9e62') + R(58, 108, 34, 24, 5, '#ff9338')
        b += R(20, 160, 84, 12, 6, '#17181c') + R(20, 182, 108, 7, 3.5, '#c9cbd3') + R(20, 196, 80, 7, 3.5, '#c9cbd3') + R(20, 236, 110, 30, 15, '#ff5d73')
    if kind == 2:
        b += C(75, 112, 36, '#d8f3fd') + D('M59 112L71 124L93 100', stroke='#2f6bf2', sw=9) + R(34, 172, 82, 12, 6, '#17181c') + R(28, 194, 94, 7, 3.5, '#c9cbd3') + R(20, 236, 110, 30, 15, '#17181c')
    return b

def flow():
    b = ''.join(G(mini(i), i * 222, (0, 26, 0)[i]) for i in range(3))
    for d, c in (('M112 250C190 250 160 90 214 90', '#2f6bf2'), ('M334 277C412 277 382 90 436 90', '#ff5d73')):
        b += D(d, stroke=c, sw=5) + mover(d, c, 2.4)
    b += D('M204 80L216 90L204 100', stroke='#2f6bf2', sw=5) + D('M426 80L438 90L426 100', stroke='#ff5d73', sw=5)
    return b + G(D('M0 0L0 34L9 26L16 41L23 38L16 23L28 22Z', '#17181c', '#fff', 3), 500, 262)

PA = 'Draw app screens on the web, press Publish, and the installed Android and iPhone app changes. No new store release.'
TOOLS = 'Kotlin Multiplatform, Compose, TypeScript, PostgreSQL'
PALT = 'Panelark. Open source. ' + PA + ' ' + TOOLS
dots = lambda w, h: ''.join(C(x, y, 1.8, '#d6d2c5') for x in range(24, w, 32) for y in range(24, h, 32))
b = dots(1280, 520) + R(0, 0, 530, 520, 0, '#f6f4ec') + G(MARK, 60, 52, 1.25) + T('Panelark', 60, 206, 74, 800, '#17181c')
b += P(PA, 62, 262, 28, 450, 1.4, 400, '#3b3d46') + T('Open source', 62, 476, 24, 700, '#2f6bf2')
save('panelark', 1280, 520, b + G(flow(), 588, 96, 1.03), PALT, '#f6f4ec')
b = dots(720, 940) + R(0, 0, 720, 480, 0, '#f6f4ec') + G(MARK, 48, 44, 1.4) + T('Panelark', 48, 222, 88, 800, '#17181c')
b += P(PA, 50, 286, 36, 620, 1.36, 400, '#3b3d46') + T('Open source', 50, 506, 32, 700, '#2f6bf2')
save('panelark-small', 720, 940, b + G(flow(), 44, 562, 1.04), PALT, '#f6f4ec')

# ---------- cards ----------
def card(name, title, text, tag, bg, art, ink=INK, soft=None, tagc=None):
    b = art + T(title, 40, 76, 46, 800, ink) + P(text, 41, 122, 26, 560, 1.36, 400, soft or ink) + T(tag, 41, 203, 23, 700, tagc or ink)
    save(name, 640, 560, b, f'{title}. {text} {tag}', bg, gap=18)

# DermaScan
skin = '<clipPath id="s"><rect x="236" y="262" width="236" height="330" rx="26"/></clipPath>'
a = C(560, 560, 250, '#ffa58a') + R(236, 262, 250, 330, 38, '#b8412c') + R(224, 250, 248, 340, 38, INK) + f'{skin}<g clip-path="url(#s)">'
a += R(236, 262, 236, 330, 0, '#f3c3a2') + D('M236 420C300 380 380 470 472 410V600H236Z', '#eab28e') + D('M330 372C346 350 384 354 390 382C394 408 362 424 342 412C324 402 322 386 330 372Z', '#7d3f2c') + D('M346 380C354 370 372 374 372 388C370 400 352 400 346 392Z', '#5b2a1e')
a += ''.join(C(x, y, 4, '#d3936f') for x, y in ((276, 330), (430, 470), (290, 470), (436, 320), (400, 510))) + '</g>'
a += D('M290 356V326H320M392 326H422V356M422 418V448H392M320 448H290V418', stroke='#fff', sw=7)
a += '<rect class="m" x="292" y="332" width="128" height="4" rx="2" fill="#fff"><animate attributeName="y" values="332;438;332" dur="3.4s" repeatCount="indefinite"/></rect>'
a += R(420, 366, 180, 96, 20, '#fff') + C(450, 398, 12, '#2f9e62') + D('M444 398L449 403L457 393', stroke='#fff', sw=4) + R(474, 392, 92, 12, 6, INK) + R(440, 428, 136, 10, 5, '#ffd9cd') + R(440, 428, 96, 10, 5, '#e2553c')
card('dermascan', 'DermaScan', 'Photograph a skin condition. A neural network reads it, then a chatbot explains.', 'Final year project', '#ff8d6d', a)

# Sibolab
a = D('M0 560V470H640V560Z', '#0a4b50')
def tube(x, lv, c): return R(x, 262, 46, 200, 23, '#d9f3ee') + D(f'M{x} {lv}H{x+46}V439A23 23 0 0 1 {x} 439Z', c) + R(x - 5, 250, 56, 24, 8, '#fff') + R(x + 10, lv + 14, 6, 60, 3, '#ffffff88')
a += ''.join(tube(48 + i * 72, v, c) for i, (v, c) in enumerate(((388, '#ffc93c'), (346, '#ff9b52'), (308, '#ff6b57'), (362, '#ffc93c')))) + R(28, 402, 304, 26, 8, '#083c40') + R(28, 450, 304, 20, 6, '#083c40')
a += R(382, 252, 224, 260, 14, '#083c40') + R(372, 242, 224, 260, 14, '#fff') + R(394, 266, 110, 14, 7, INK) + R(394, 290, 72, 9, 4.5, '#b9d5d3')
a += D('M394 424H574M394 390H574M394 356H574', stroke='#dcebea', sw=3) + D('M396 416C430 412 440 402 462 372S500 326 520 342S552 392 572 398', stroke='#ff6b57', sw=7) + ''.join(C(x, y, 8, '#0f6a70') for x, y in ((396, 416), (462, 372), (520, 342), (572, 398)))
a += R(394, 446, 120, 9, 4.5, '#b9d5d3') + R(394, 466, 160, 9, 4.5, '#b9d5d3')
card('sibolab', 'Sibolab Portal', 'Runs a breath test lab: orders come in, kits ship, and reports go out to patients.', 'Client work', '#0f6a70', a, '#fff', '#dff3f1', '#ffc93c')

# Orders portal (client name stays private)
a = D('M0 560V478H640V560Z', '#eda90f') + R(0, 470, 640, 14, 0, INK) + ''.join(C(40 + i * 80, 498, 15, INK) + C(40 + i * 80, 498, 6, '#ffc93c') for i in range(8))
def box(x, y, s):
    return G(D('M0 40L70 0H230L160 40Z', '#f0c79a') + R(0, 40, 160, 130, 0, '#d99a5e') + D('M160 40L230 0V130L160 170Z', '#b87840') + D('M62 40L132 0H160L92 40V92H62Z', '#fff3dc') + R(18, 108, 74, 46, 4, '#fff') + ''.join(R(26 + i * 9, 116, (3, 5, 2, 4, 3, 5)[i], 22, 0, INK) for i in range(6)) + R(26, 143, 40, 5, 2, '#b9b9b9'), x, y, s)
a += box(34, 300, 1) + box(420, 334, .8)
a += R(296, 262, 98, 64, 18, '#fff') + D('M322 326L330 346L350 326Z', '#fff') + D('M324 294L338 308L366 280', stroke='#2743f5', sw=8)
a += D('M282 420H396', stroke=INK, sw=6, extra='stroke-dasharray="1 16"') + D('M388 406L404 420L388 434', stroke=INK, sw=6)
card('orders-portal', 'Orders Portal', 'Shop orders arrive by themselves, labels print, and every step sends its own email.', 'Client work, name kept private', '#ffc93c', a)

# Nimbuss
a = C(520, 270, 38, '#ffe6a3') + ''.join(C(x, y, r, '#8e9ce0') for x, y, r in ((420, 236, 3), (470, 300, 2.5), (600, 330, 3), (60, 262, 3), (190, 246, 2.5), (330, 262, 3)))
a += D('M0 372C80 330 150 344 230 362S420 316 520 350S610 344 640 336V560H0Z', '#222d5c') + D('M0 404H640V560H0Z', '#2b386f')
a += D('M296 404H344L560 560H80Z', '#141a36') + ''.join(D(f'M{320-w} {y}H{320+w}L{320+w*1.3:.0f} {y+h}H{320-w*1.3:.0f}Z', '#ffc93c') for y, h, w in ((414, 14, 2.4), (440, 20, 4), (474, 28, 6)))
a += G(D('M18 40L34 8Q38 0 48 0H112Q122 0 126 8L142 40Z', '#ff8d6d') + D('M34 38L46 12H114L126 38Z', '#141a36') + R(0, 36, 160, 56, 16, '#ff6b57') + R(14, 84, 28, 26, 7, '#0c1024') + R(118, 84, 28, 26, 7, '#0c1024') + R(12, 52, 32, 14, 7, '#ffe6a3') + R(116, 52, 32, 14, 7, '#ffe6a3') + R(58, 60, 44, 16, 4, '#fff'), 352, 414, .92)
hr = 'M0 318H150L172 318L188 272L212 366L232 296L246 318H640'
a += D(hr, stroke='#7ff0c0', sw=6) + mover(hr, '#fff', 3.4)
card('nimbuss', 'Nimbuss', 'Watches a driver’s health and activity through the day, so long shifts stay safe.', 'Android and iPhone', '#182046', a, '#fff', '#d5dcfb', '#7ff0c0')

# Companion Plus
def sheet(x, y, c, rot=0):
    return f'<g transform="translate({x} {y}) rotate({rot})">{R(6, 8, 128, 160, 14, "#a992e8")}{R(0, 0, 128, 160, 14, "#fff")}{R(16, 18, 34, 34, 10, c)}{D("M33 26V44M24 35H42", stroke="#fff", sw=6)}{R(60, 24, 50, 9, 4.5, INK)}{R(60, 40, 34, 7, 3.5, "#cfc4ee")}' + ''.join(R(16, 70 + i * 22, w, 8, 4, '#cfc4ee') for i, w in enumerate((96, 78, 90, 54))) + '</g>'
a = C(90, 590, 220, '#cdbcff')
paths = ('M196 300C270 300 260 380 330 380', 'M196 460C270 460 260 380 330 380')
a += ''.join(D(p, stroke='#6a49d8', sw=5) for p in paths) + mover(paths[0], '#ff6b57', 2.4) + mover(paths[1], '#2743f5', 2.4, .8)
a += sheet(52, 232, '#ff6b57', -5) + sheet(74, 352, '#2743f5', 4)
a += R(340, 246, 250, 268, 26, '#a992e8') + R(330, 236, 250, 268, 26, INK) + R(342, 248, 226, 244, 18, '#fff') + C(384, 292, 24, '#ffc93c') + C(384, 285, 9, INK) + D('M368 308A16 14 0 0 1 400 308Z', INK) + R(420, 276, 110, 13, 6.5, INK) + R(420, 298, 74, 9, 4.5, '#cfc4ee')
a += R(360, 334, 92, 62, 14, '#ffe0da') + R(460, 334, 92, 62, 14, '#dfe6ff') + D('M374 368H390L398 350L410 384L418 368H438', stroke='#e2553c', sw=5) + D('M478 382V366M498 382V350M518 382V360M536 382V356', stroke='#2743f5', sw=7) + R(360, 414, 192, 9, 4.5, '#cfc4ee') + R(360, 434, 150, 9, 4.5, '#cfc4ee') + R(360, 456, 100, 22, 11, '#6a49d8')
card('companion-plus', 'Companion Plus', 'One app for doctors and patients that joins records from several hospital systems.', 'Android', '#e4daff', a, tagc='#5533c4')

# IPFS blockchain
N = [(320, 300), (92, 352), (548, 352), (150, 486), (490, 486)]
edges = [(0, 1), (0, 2), (1, 3), (2, 4), (3, 4), (1, 4), (2, 3), (0, 3), (0, 4)]
a = C(600, 200, 170, '#a9ecc9') + ''.join(D(f'M{N[i][0]} {N[i][1]}L{N[j][0]} {N[j][1]}', stroke='#5fbf92', sw=4) for i, j in edges)
def cube(x, y, s, c, l, r): return G(D('M0 -50L44 -25L0 0L-44 -25Z', l) + D('M-44 -25L0 0V50L-44 25Z', c) + D('M44 -25L0 0V50L44 25Z', r), x, y, s)
cs = (('#2743f5', '#8ea2ff', '#1a2fb8'), ('#ff6b57', '#ffb0a3', '#c94333'), ('#ffc93c', '#ffe59b', '#d99c10'), ('#0f6a70', '#57b3b3', '#0a4b50'), ('#6a49d8', '#b6a1f7', '#4a2fa8'))
a += ''.join(mover(f'M{N[i][0]} {N[i][1]}L{N[j][0]} {N[j][1]}', INK, 2.8, k * .5) for k, (i, j) in enumerate(((0, 4), (1, 3), (2, 3)))) + ''.join(cube(x, y, (1.0, .86, .86, .8, .8)[i], *cs[i]) for i, (x, y) in enumerate(N))
card('ipfs-blockchain', 'IPFS Blockchain', 'Computers on a private network run a job and mine the result into a block.', 'Open source, written in Go', '#c5f5dc', a, tagc='#0b6b45')

# ---------- buttons and tools, for light and dark pages ----------
THEMES = {'light': ('#10142b', '#59607a', '#2743f5', '#fff'), 'dark': ('#f0f3ff', '#9aa4c4', '#ffc93c', '#10142b')}
STACK = [('Mobile', 'Kotlin Compose Flutter Swift', 'kotlin jetpackcompose flutter swift'),
         ('Web', 'React TypeScript Vite', 'react typescript vite'),
         ('Server', 'Node.js FastAPI .NET Go', 'nodedotjs fastapi - go'),
         ('Data', 'PostgreSQL MongoDB Firebase', 'postgresql mongodb firebase'),
         ('AI', 'TensorFlow LiveKit n8n', 'tensorflow livekit n8n'),
         ('Cloud', 'AWS Docker', '- docker')]
def icon(slug, x, y, s, fill):
    d = re.search(r' d="([^"]+)"', open(f'{MODS}/simple-icons/icons/{slug}.svg').read())[1]
    return f'<path transform="translate({x} {y}) scale({s/24})" fill="{fill}" d="{d}"/>'
for th, (ink, soft, acc, on) in THEMES.items():
    for name, label, main in (('email', 'Email me', True), ('linkedin', 'LinkedIn', False)):
        w = round(width(label, 30, 700)) + 72
        b = R(2, 2, w - 4, 68, 34, acc if main else 'none', '' if main else f'stroke="{ink}" stroke-width="3"') + T(label, w / 2, 46, 30, 700, on if main else ink, 'middle')
        save(f'{name}-{th}', w, 72, b, label)
    for small in (False, True):
        W, sz, ic, row, lx = (720, 34, 34, 0, 0) if small else (1280, 31, 32, 78, 190)
        b, y = '', 44
        for g, names, slugs in STACK:
            b += T(g, 0, y, sz, 800, acc)
            x = lx
            if small: y += 54
            for n, s in zip(names.split(), slugs.split()):
                w = (0 if s == '-' else ic + 12) + width(n, sz, 500)
                if x + w > W: x = lx; y += 54
                if s != '-': b += icon(s, x, y - sz * .36 - ic / 2, ic, soft)
                b += T(n, x + w - width(n, sz, 500), y, sz, 500, ink); x += w + (36 if small else 48)
            y += 78 if small else row
        save(f'tools{"-small" if small else ""}-{th}', W, y - (66 if small else 56), b, 'Tools: ' + '; '.join(f'{g}: {n.replace(" ", ", ")}' for g, n, _ in STACK))
