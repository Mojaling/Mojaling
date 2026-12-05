# -*- coding: utf-8 -*-
"""Botanical 디자인: 섹션마다 라이트/다크 SVG를 만든다(글자는 아직 <text>, build.py가 도형으로 바꾼다).
선택 코드 H1-A3-S1-P1-D1-C2-T2-F1. 움직임은 SVG 안의 CSS @keyframes만 쓰고, '동작 줄이기'를 켠 사람에게는 멈춘다."""
import base64
import json
import math
import os

import data as C
from textpath import measure as tw

HERE = os.path.dirname(os.path.abspath(__file__))
SANS = "'Noto Sans KR','Pretendard','Malgun Gothic','Apple SD Gothic Neo',sans-serif"
W = 1000

PAL = {
    'light': dict(bg='#F3F6EE', ink='#1F2D24', sub='#5E6E63', g='#2F7D4E', g2='#86B86A', acc='#E0A030', soil='#C6D1BB',
                  line='#E0E7D9', card='#F3F6EE', cardline='#DCE5D3', paper='#FFFFFF', onG='#FFFFFF'),
    'dark': dict(bg='#0F1712', ink='#E2EDE3', sub='#8FA597', g='#5CC48A', g2='#2F7050', acc='#F2B84B', soil='#2B3B31',
                 line='#1E2A23', card='#111A14', cardline='#223129', paper='#0B110D', onG='#0B140E'),
}


class LCG:
    def __init__(self, seed):
        self.s = seed

    def r(self):
        self.s = (self.s * 1103515245 + 12345) % (2 ** 31)
        return self.s / 2 ** 31


def E(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')


def wrap(s, size, maxw, w=400):
    lines, cur = [], ''
    for wd in s.split(' '):
        cand = wd if not cur else cur + ' ' + wd
        if tw(cand, size, w) <= maxw:
            cur = cand
            continue
        if cur:
            lines.append(cur)
        cur = ''
        if tw(wd, size, w) <= maxw:
            cur = wd
        else:
            for ch in wd:
                if tw(cur + ch, size, w) > maxw and cur:
                    lines.append(cur)
                    cur = ch
                else:
                    cur += ch
    if cur:
        lines.append(cur)
    return lines


def T(x, y, s, size, fill, w=None, anchor=None, cls=None, d=None, ls=None, raw=False, op=None):
    a = [f'x="{x:.1f}"', f'y="{y:.1f}"', f'font-family="{SANS}"', f'font-size="{size:g}"', f'fill="{fill}"']
    if w:
        a.append(f'font-weight="{w}"')
    if anchor:
        a.append(f'text-anchor="{anchor}"')
    if ls:
        a.append(f'letter-spacing="{ls:g}"')
    if op is not None:
        a.append(f'opacity="{op:g}"')
    if cls:
        a.append(f'class="{cls}"')
    if d is not None:
        a.append(f'style="animation-delay:{d:.2f}s"')
    return f'<text {" ".join(a)}>{s if raw else E(s)}</text>'


def dots(items, P, sep=None, strong=()):
    joint = f'<tspan fill="{sep or P["g2"]}">  ·  </tspan>'
    return joint.join(f'<tspan fill="{P["ink"]}" font-weight="700">{E(i)}</tspan>' if i in strong else E(i) for i in items)


# ------------------------------------------------------------------ 틀과 움직임
def css(i):
    return (f'@keyframes {i}u{{from{{opacity:0;transform:translateY(9px)}}}}'
            f'@keyframes {i}d{{from{{stroke-dashoffset:1}}}}'
            f'@keyframes {i}p{{from{{opacity:0;transform:scale(0)}}}}'
            f'@keyframes {i}s{{from{{transform:rotate(-2.6deg)}}to{{transform:rotate(2.6deg)}}}}'
            f'@keyframes {i}f{{from{{opacity:0}}}}'
            f'#{i} .r{{animation:{i}u .7s cubic-bezier(.2,.7,.2,1) both}}'
            f'#{i} .st{{stroke-dasharray:1;animation:{i}d 1.1s cubic-bezier(.4,.1,.3,1) both}}'
            f'#{i} .lf{{transform-box:fill-box;transform-origin:left center;animation:{i}p .5s cubic-bezier(.3,1.5,.5,1) both}}'
            f'#{i} .bd{{transform-box:fill-box;transform-origin:center;animation:{i}p .5s cubic-bezier(.3,1.7,.5,1) both}}'
            f'#{i} .sw{{animation:{i}s 3.2s ease-in-out infinite alternate}}'
            f'#{i} .fd{{animation:{i}f .8s ease both}}')


def svg(i, w, h, body, label):
    red = f'@media (prefers-reduced-motion: reduce){{#{i} *{{animation:none!important}}}}'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" id="{i}" viewBox="0 0 {w:g} {h:.0f}" width="{w:g}" height="{h:.0f}" '
            f'role="img" aria-label="{E(label)}"><style>{css(i)}{red}</style>{"".join(body)}</svg>')


def qpt(p0, p1, p2, t):
    a = (1 - t) ** 2; b = 2 * (1 - t) * t; c = t * t
    return (a * p0[0] + b * p1[0] + c * p2[0], a * p0[1] + b * p1[1] + c * p2[1])


def qtan(p0, p1, p2, t):
    return (2 * (1 - t) * (p1[0] - p0[0]) + 2 * t * (p2[0] - p1[0]), 2 * (1 - t) * (p1[1] - p0[1]) + 2 * t * (p2[1] - p1[1]))


def leaf(x, y, rot, L, fill, d):
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({rot:.1f})"><path class="lf" '
            f'd="M0 0 C{L*.3:.1f} {-L*.36:.1f} {L*.74:.1f} {-L*.32:.1f} {L:.1f} 0 C{L*.74:.1f} {L*.32:.1f} {L*.3:.1f} {L*.36:.1f} 0 0Z" '
            f'fill="{fill}" style="animation-delay:{d:.2f}s"/></g>')


def sprout(P, x, yg, h, lean=0.0, seed=0, d0=0.0, sw=1.8, leafmax=18, bud=False, sway=True, bud_r=4.5, top=None):
    p0 = (x, yg); p1 = (x + lean * .1, yg - h * .55); p2 = (x + lean, yg - h)
    o = [f'<g class="sw" style="transform-origin:{x:.1f}px {yg:.1f}px;animation-delay:{d0 + .9:.2f}s">' if sway else '<g>']
    o.append(f'<path class="st" pathLength="1" d="M{p0[0]:.1f} {p0[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}" '
             f'stroke="{P["g"]}" stroke-width="{sw:g}" stroke-linecap="round" fill="none" style="animation-delay:{d0:.2f}s"/>')
    ts = [0.32, 0.58, 0.8] if h > 100 else [0.42, 0.72] if h > 45 else [0.55] if h > 24 else []
    for j, tt in enumerate(ts):
        px, py = qpt(p0, p1, p2, tt)
        tx, ty = qtan(p0, p1, p2, tt)
        ang = math.degrees(math.atan2(ty, tx))
        side = 1 if (j + seed) % 2 == 0 else -1
        L = min((h * .24 + 8) * (1 - .25 * tt), leafmax)
        o.append(leaf(px, py, ang + side * 52, L, P['g2'] if (seed + j) % 3 else P['g'], d0 + .35 + tt * .6))
    if bud:
        o.append(f'<circle class="bd" cx="{p2[0]:.1f}" cy="{p2[1]-bud_r+.5:.1f}" r="{bud_r:g}" fill="{P["acc"]}" style="animation-delay:{d0+1.0:.2f}s"/>')
    else:
        ang = math.degrees(math.atan2(*reversed(qtan(p0, p1, p2, 1))))
        L = top or min(h * .14 + 6, leafmax * .75)
        for sg in (-1, 1):
            o.append(leaf(p2[0], p2[1], ang + sg * 32, L, P['g'], d0 + .95))
    o.append('</g>')
    return ''.join(o)


def tufts(P, x1, x2, yg, seed=3, step=26):
    r = LCG(seed)
    o = []
    for i in range(int((x2 - x1) / step)):
        bx = x1 + 10 + i * step + r.r() * 10
        bh = 4 + r.r() * 6
        o.append(f'<path d="M{bx-3:.1f} {yg} L{bx-1:.1f} {yg-bh:.1f} M{bx+1:.1f} {yg} L{bx+3.5:.1f} {yg-bh*.75:.1f}" '
                 f'stroke="{P["soil"]}" stroke-width="1.5" stroke-linecap="round" fill="none"/>')
    return ''.join(o)


def card(x, y, w, h, P, rx=12):
    return f'<rect x="{x+.5:.1f}" y="{y+.5:.1f}" width="{w-1:.1f}" height="{h-1:.1f}" rx="{rx}" fill="{P["card"]}" stroke="{P["cardline"]}"/>'


def para(x, y, s, size, fill, maxw, lh, w=None, d0=0.0, dd=.08, anchor=None):
    lines = wrap(s, size, maxw, w or 400)
    return ''.join(T(x, y + i * lh, ln, size, fill, w=w, cls='r', d=d0 + i * dd, anchor=anchor) for i, ln in enumerate(lines)), len(lines)


def link_hint(x, y, label, P, d=1.2):
    return T(x, y, f'{label} →', 12.5, P['g'], w=600, anchor='end', cls='r', d=d)


# ------------------------------------------------------------------ 섹션 제목 띠
def title(t, eng, kor, i):
    P = PAL[t]
    o = [sprout(P, 10, 33, 18, lean=1.5, seed=1, d0=0, sw=1.6, leafmax=9, top=8.5)]
    x = 26
    o.append(T(x, 28, eng, 11.5, P['g'], w=700, ls=2.2, cls='r', d=.05))
    x += tw(eng, 11.5, 700, 2.2) + 10
    o.append(T(x, 29, kor, 16, P['ink'], w=700, cls='r', d=.12))
    x += tw(kor, 16, 700) + 16
    o.append(f'<path class="st" pathLength="1" d="M{x:.1f} 23.5 L{W-2} 23.5" stroke="{P["soil"]}" stroke-width="1.5" stroke-linecap="round" style="animation-delay:.25s"/>')
    return svg(i, W, 40, o, f'{eng} {kor}')


# ------------------------------------------------------------------ H1 배너 (2단계 D-M2-D3 그대로)
def _approx_w(s, size):
    """2단계 시안에서 쓴 어림 폭. 고른 배너와 자리를 똑같이 맞추려고 그대로 쓴다."""
    tot = 0
    for c in s:
        o = ord(c)
        if 0xAC00 <= o <= 0xD7A3 or 0x3130 <= o <= 0x318F:
            tot += 1.0
        elif c == ' ':
            tot += .26
        elif c in '·.,:;!|\'"()':
            tot += .3
        elif c in 'ijlI':
            tot += .27
        elif c in 'mwMW':
            tot += .85
        elif c.isupper():
            tot += .66
        elif c.isdigit():
            tot += .57
        else:
            tot += .54
    return tot * size


def header(t):
    P = PAL[t]; H = 220; i = 'bD'
    css_ = ('@keyframes D-sway{from{transform:rotate(-2.6deg)}to{transform:rotate(2.6deg)}}'
            '@keyframes D-draw{from{stroke-dashoffset:1}}'
            '@keyframes D-pop{from{opacity:0;transform:scale(0)}}'
            '@keyframes D-up{from{opacity:0;transform:translateY(10px)}}'
            f'#{i} .sw{{animation:D-sway 3.2s ease-in-out infinite alternate}}'
            f'#{i} .st{{stroke-dasharray:1;animation:D-draw 1.1s cubic-bezier(.4,.1,.3,1) both}}'
            f'#{i} .lf{{transform-box:fill-box;transform-origin:left center;animation:D-pop .5s cubic-bezier(.3,1.5,.5,1) both}}'
            f'#{i} .bd{{transform-box:fill-box;transform-origin:center;animation:D-pop .5s cubic-bezier(.3,1.7,.5,1) both}}'
            f'#{i} .r{{animation:D-up .7s cubic-bezier(.2,.7,.2,1) both}}'
            f'@media (prefers-reduced-motion: reduce){{#{i} *{{animation:none!important}}}}')
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" id="{i}" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
         f'aria-label="{E(C.NAME)} {C.HANDLE} 배너"><style>{css_}</style>',
         f'<rect width="{W}" height="{H}" rx="14" fill="{P["bg"]}"/>']
    x0 = 64
    o.append(T(x0, 46, C.COHORT, 11.5, P['g'], w=700, ls=2, cls='r', d=.10))
    nx = x0 + _approx_w(C.NAME, 30) + 30 * .3
    o.append('<g class="r" style="animation-delay:0.22s">' + T(x0, 80, C.NAME, 30, P['ink'], w=700)
             + T(nx, 80, '@' + C.HANDLE, 15, P['g'], w=500) + '</g>')
    o.append(T(x0, 110, C.ROLE, 15, P['ink'], w=500, cls='r', d=.34))
    o.append(T(x0, 138, C.TAG1, 13.5, P['sub'], cls='r', d=.46))
    o.append(T(x0, 158, C.TAG2, 13.5, P['sub'], cls='r', d=.58))
    o.append(T(x0, 192, dots(C.STACK_LINE, P, sep=P['g2'] if t == 'light' else P['g']), 12.5, P['sub'], raw=True, cls='r', d=.70))
    yg = H - 40
    gx1, gx2 = 550, W - 48
    o.append(f'<line x1="{gx1}" y1="{yg}" x2="{gx2}" y2="{yg}" stroke="{P["soil"]}" stroke-width="2" stroke-linecap="round"/>')
    rnd = LCG(10)
    for k in range(int((gx2 - gx1) / 26)):
        bx = gx1 + 10 + k * 26 + rnd.r() * 10
        bh = 5 + rnd.r() * 7
        o.append(f'<path d="M{bx-3:.1f} {yg} L{bx-1:.1f} {yg-bh:.1f} M{bx+1:.1f} {yg} L{bx+3.5:.1f} {yg-bh*.75:.1f}" stroke="{P["soil"]}" stroke-width="1.6" stroke-linecap="round" fill="none"/>')
    n, hmin, hmax, x1, x2 = 9, 52, 120, 580, 930
    plants, tallest = [], None
    for k in range(n):
        x = x1 + (x2 - x1) * (k / (n - 1)) + (rnd.r() - .5) * 18
        h = hmin + (hmax - hmin) * (0.35 + 0.65 * math.sin(math.pi * (k + .5) / n)) * (0.75 + .25 * rnd.r())
        h = min(h, yg - 26)
        lean = (rnd.r() - .5) * 26
        plants.append((x, h, lean))
        if tallest is None or h > plants[tallest][1]:
            tallest = k
    for k, (x, h, lean) in enumerate(plants):
        p0 = (x, yg); p1 = (x + lean * .1, yg - h * .55); p2 = (x + lean, yg - h)
        sd = .9 + k * .14
        g = [f'<g class="sw" style="transform-origin:{x:.1f}px {yg}px;animation-delay:{1.4 + k * .17:.2f}s">',
             f'<path class="st" pathLength="1" d="M{p0[0]:.1f} {p0[1]:.1f} Q{p1[0]:.1f} {p1[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}" '
             f'stroke="{P["g"]}" stroke-width="1.8" stroke-linecap="round" fill="none" style="animation-delay:{sd:.2f}s"/>']
        ts_ = [0.32, 0.58, 0.8] if h > 100 else [0.42, 0.72]
        for j, tt in enumerate(ts_):
            px, py = qpt(p0, p1, p2, tt)
            tx, ty = qtan(p0, p1, p2, tt)
            ang = math.degrees(math.atan2(ty, tx))
            side = 1 if (j + k) % 2 == 0 else -1
            Ll = min((h * .24 + 8) * (1 - .25 * tt), 20)
            g.append(leaf(px, py, ang + side * 52, Ll, P['g2'] if (k + j) % 3 else P['g'], sd + .35 + tt * .6))
        if k == tallest:
            g.append(f'<circle class="bd" cx="{p2[0]:.1f}" cy="{p2[1]-4:.1f}" r="4.5" fill="{P["acc"]}" style="animation-delay:{sd + 1.0:.2f}s"/>')
        else:
            ang = math.degrees(math.atan2(*reversed(qtan(p0, p1, p2, 1))))
            Ll = min(h * .14 + 6, 13)
            for sg in (-1, 1):
                g.append(leaf(p2[0], p2[1], ang + sg * 32, Ll, P['g'], sd + .95))
        g.append('</g>')
        o.append(''.join(g))
    o.append('</svg>')
    return ''.join(o)


# ------------------------------------------------------------------ A3 소개: 덩굴에 매단 3원칙
def about(t):
    P = PAL[t]; i = f'ab{t[0]}'
    o = []
    s, n = para(0, 18, C.ABOUT, 14, P['ink'], W, 23, d0=.1)
    o.append(s)
    vy = 18 + (n - 1) * 23 + 48
    pts = [(6 + (W - 12) * k / 100, vy + math.sin(k / 100 * math.pi * 3) * 7) for k in range(101)]
    o.append(f'<path class="st" pathLength="1" d="M{" L".join(f"{x:.1f} {y:.1f}" for x, y in pts)}" stroke="{P["g"]}" '
             f'stroke-width="2" stroke-linecap="round" fill="none" style="animation-delay:.3s"/>')
    r = LCG(9)
    for k in range(4, 100, 6):
        x, y = pts[k]
        o.append(leaf(x, y, -90 + (35 if k % 12 else -35) + (r.r() - .5) * 20, 9 + r.r() * 4, P['g2'], .3 + k / 100 * 1.1))
    colw = W / 3
    maxh = 0
    for k, (head, body) in enumerate(C.STRENGTHS):
        cx = colw * k + colw / 2
        nx, ny = pts[int((cx - 6) / (W - 12) * 100)]
        dd = .6 + k * .3
        o.append(f'<circle class="bd" cx="{nx:.1f}" cy="{ny:.1f}" r="6" fill="{P["acc"] if k == 1 else P["g"]}" style="animation-delay:{dd:.2f}s"/>')
        o.append(f'<path class="st" pathLength="1" d="M{nx:.1f} {ny+7:.1f} L{nx:.1f} {vy+30:.1f}" stroke="{P["soil"]}" stroke-width="1.4" style="animation-delay:{dd+.1:.2f}s"/>')
        o.append(T(cx, vy + 52, head, 15, P['ink'], w=700, anchor='middle', cls='r', d=dd + .15))
        lines = wrap(body, 13, colw - 40)
        for j, ln in enumerate(lines):
            o.append(T(cx, vy + 76 + j * 20, ln, 13, P['sub'], anchor='middle', cls='r', d=dd + .2 + j * .05))
        maxh = max(maxh, vy + 76 + (len(lines) - 1) * 20 + 10)
    return svg(i, W, maxh, o, '소개')


# ------------------------------------------------------------------ S1 기술: 분류 표
def stack(t):
    P = PAL[t]; i = f'st{t[0]}'
    o = []
    rh, lw, y = 34, 150, 0
    for k, (cat, items) in enumerate(C.STACK):
        d = .1 + k * .08
        o.append(T(0, y + 22, cat, 11.5, P['g'], w=700, ls=1.6, cls='r', d=d))
        strong = {nm for nm, s in items if s}
        o.append(T(lw, y + 22, dots([nm for nm, _ in items], P, strong=strong), 14, P['sub'], raw=True, cls='r', d=d + .05))
        y += rh
        if k < len(C.STACK) - 1:
            o.append(f'<path class="st" pathLength="1" d="M0 {y:.1f} L{W} {y:.1f}" stroke="{P["line"]}" stroke-width="1" style="animation-delay:{d+.1:.2f}s"/>')
    return svg(i, W, y + 2, o, '기술 스택')


# ------------------------------------------------------------------ P1 대표 프로젝트: 가로 카드
def img_uri(name):
    with open(os.path.join(HERE, 'img', name), 'rb') as f:
        return 'data:image/jpeg;base64,' + base64.b64encode(f.read()).decode('ascii')


def box(x, y, w, h, P, l1, l2=None, hi=False, d=0.0):
    fill, ink = (P['g'], P['onG']) if hi else (P['card'], P['ink'])
    sub = P['onG'] if hi else P['sub']
    o = [f'<g class="r" style="animation-delay:{d:.2f}s"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" stroke="{P["g"] if hi else P["cardline"]}"/>']
    if l2:
        o.append(T(x + w / 2, y + h / 2 - 3, l1, 12.5, ink, w=700, anchor='middle'))
        o.append(T(x + w / 2, y + h / 2 + 13, l2, 10.5, sub, anchor='middle', op=.9 if hi else None))
    else:
        o.append(T(x + w / 2, y + h / 2 + 4.5, l1, 12.5, ink, w=700, anchor='middle'))
    o.append('</g>')
    return ''.join(o)


def arrow(x1, y1, x2, y2, P, d):
    a = math.atan2(y2 - y1, x2 - x1)
    h1 = (x2 - 6 * math.cos(a - .5), y2 - 6 * math.sin(a - .5)); h2 = (x2 - 6 * math.cos(a + .5), y2 - 6 * math.sin(a + .5))
    return (f'<path class="st" pathLength="1" d="M{x1} {y1} L{x2} {y2}" stroke="{P["g2"]}" stroke-width="1.6" fill="none" style="animation-delay:{d:.2f}s"/>'
            f'<path class="fd" d="M{h1[0]:.1f} {h1[1]:.1f} L{x2} {y2} L{h2[0]:.1f} {h2[1]:.1f}" stroke="{P["g2"]}" stroke-width="1.6" fill="none" stroke-linecap="round" style="animation-delay:{d+.5:.2f}s"/>')


def masil_diagram(P, d0):
    """마실은 레포에 화면 캡처가 없어 AI 여행 도우미 구조를 도식으로 그린다."""
    return ''.join([
        T(18, 22, 'AI 여행 도우미 · plan 방식', 10.5, P['g'], w=700, ls=.6, cls='r', d=d0),
        box(18, 34, 70, 34, P, '질문', d=d0 + .1), arrow(90, 51, 112, 51, P, d0 + .3),
        box(114, 34, 228, 34, P, 'LLM', '계획 초안 · 답변 문장', d=d0 + .25), arrow(228, 70, 228, 88, P, d0 + .5),
        box(114, 90, 228, 46, P, '서버 Planner · PlanValidator', '단계 순서 · 날짜 · 날씨 조건을 코드가 결정', hi=True, d=d0 + .45),
        arrow(228, 138, 228, 156, P, d0 + .7),
        box(114, 158, 108, 40, P, 'Tool 6개', d=d0 + .65), arrow(224, 178, 236, 178, P, d0 + .85),
        box(238, 158, 104, 40, P, 'MySQL', '관광정보 49,793건', d=d0 + .8),
        T(18, 214, 'LLM은 문장, 판단은 서버 코드', 10.5, P['sub'], cls='r', d=d0 + 1.0),
        sprout(P, 52, 200, 34, lean=3, seed=2, d0=d0 + .9, sw=1.5, leafmax=9, bud=True, bud_r=3.5)])


def picture(p, x, y, w, h, P, cid, d=.2):
    o = [f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9"/></clipPath>']
    if p['img']:
        o.append(f'<g class="fd" style="animation-delay:{d:.2f}s"><image href="{img_uri(p["img"])}" x="{x}" y="{y}" width="{w}" height="{h}" '
                 f'preserveAspectRatio="xMidYMin slice" clip-path="url(#{cid})"/></g>')
    else:
        s = min(w / 360, h / 225)
        o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="9" fill="{P["paper"]}"/>')
        o.append(f'<g transform="translate({x + (w - 360 * s) / 2:.1f} {y + (h - 225 * s) / 2:.1f}) scale({s:.3f})">{masil_diagram(P, d)}</g>')
    o.append(f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="9" fill="none" stroke="{P["cardline"]}"/>')
    return ''.join(o)


def metrics(ms, x, y, w, P, d0=.5):
    n, gap = len(ms), 14
    cw = (w - gap * (n - 1)) / n
    o, hmax = [], 0
    for k, (v, cap) in enumerate(ms):
        cx = x + k * (cw + gap)
        d = d0 + k * .12
        o.append(f'<path class="st" pathLength="1" d="M{cx:.1f} {y:.1f} L{cx+cw:.1f} {y:.1f}" stroke="{P["soil"]}" stroke-width="1.5" style="animation-delay:{d:.2f}s"/>')
        o.append(T(cx, y + 28, v, 21, P['acc'] if k == 0 else P['g'], w=800, cls='r', d=d + .05))
        lines = wrap(cap, 12, cw - 4)
        for j, ln in enumerate(lines):
            o.append(T(cx, y + 48 + j * 17, ln, 12, P['sub'], cls='r', d=d + .1))
        hmax = max(hmax, 48 + (len(lines) - 1) * 17)
    return ''.join(o), hmax


def project(t, p):
    P = PAL[t]; i = f'p{p["key"][:2]}{t[0]}'; pad, imgw, imgh = 20, 360, 225
    tx = pad + imgw + 26; twid = W - tx - pad
    o = []
    y = pad + 26
    o.append(T(tx, y, p['name'], 19, P['ink'], w=800, cls='r', d=.15)); y += 23
    s, n = para(tx, y, p['sub'], 13.5, P['sub'], twid, 20, d0=.22); o.append(s); y += (n - 1) * 20 + 22
    o.append(T(tx, y, p['meta'], 12.5, P['g'], w=600, cls='r', d=.3)); y += 18
    m, mh = metrics(p['metrics'], tx, y, twid, P, d0=.45); o.append(m); y += mh + 24
    s, n = para(tx, y, p['note'], 12.5, P['sub'], twid, 18, d0=.9); o.append(s); y += (n - 1) * 18 + 24
    o.append(T(tx, y, dots(p['stack'], P), 12.5, P['sub'], raw=True, cls='r', d=1.0))
    H = max(pad + imgh + pad, y + 30)
    body = [card(0, 0, W, H, P, rx=14), picture(p, pad, pad, imgw, imgh, P, f'{i}c', d=.2)] + o + [link_hint(W - pad, H - 16, p['link_label'], P)]
    return svg(i, W, H, body, f'{p["name"]} — {p["sub"]}')


# ------------------------------------------------------------------ D1 그 밖의 프로젝트: 한 줄 목록
def side(t, s, k):
    P = PAL[t]; H = 58; i = f'sd{k}{t[0]}'
    o = [leaf(6, 24, -60, 11, P['g'], .1), leaf(8, 24, -120, 8, P['g2'], .15),
         T(26, 24, s['name'], 15, P['ink'], w=700, cls='r', d=.1),
         T(26 + tw(s['name'], 15, 700) + 12, 24, s['sub'], 13, P['sub'], cls='r', d=.15),
         T(W - 4, 24, s['meta'], 12, P['g'], w=600, anchor='end', cls='r', d=.2),
         T(26, 45, s['result'], 12.5, P['sub'], cls='r', d=.25),
         T(W - 4, 45, '  ·  '.join(s['stack']), 12, P['sub'], anchor='end', cls='r', d=.3),
         f'<path class="st" pathLength="1" d="M0 {H-1} L{W} {H-1}" stroke="{P["line"]}" stroke-width="1" style="animation-delay:.3s"/>']
    return svg(i, W, H, o, f'{s["name"]} — {s["sub"]}')


# ------------------------------------------------------------------ C2 활동과 자격: 두 단 목록
def activity(t):
    P = PAL[t]; i = f'ac{t[0]}'
    o = [T(0, 20, 'ACTIVITY', 11.5, P['g'], w=700, ls=1.6, cls='r', d=.05),
         T(660, 20, 'CERTIFICATES', 11.5, P['g'], w=700, ls=1.6, cls='r', d=.05),
         f'<path class="st" pathLength="1" d="M630 8 L630 220" stroke="{P["line"]}" stroke-width="1" style="animation-delay:.2s"/>']
    rows = [(C.EDU['full'], f'{C.EDU["period"]} · {C.EDU["course"]}')]
    rows += [(nm, f'{s[:7].replace("-", ".")} · {res} · {team}') for nm, res, team, s, e in C.CONTESTS]
    y = 50
    for k, (a, b) in enumerate(rows):
        d = .15 + k * .12
        o.append(leaf(4, y - 4, -60, 10, P['g'], d) + leaf(6, y - 4, -120, 7, P['g2'], d + .05))
        o.append(T(22, y, a, 14, P['ink'], w=700, cls='r', d=d))
        o.append(T(22, y + 19, b, 12.5, P['sub'], cls='r', d=d + .05))
        y += 46
    y2 = 50
    for k, c in enumerate(C.CERTS):
        d = .3 + k * .12
        o.append(leaf(664, y2 - 4, -60, 10, P['acc'] if k == 0 else P['g'], d))
        o.append(T(682, y2, c, 14, P['ink'], w=700, cls='r', d=d))
        y2 += 34
    return svg(i, W, max(y, y2) - 14, o, '활동과 자격')


# ------------------------------------------------------------------ T2 주간 새싹 정원
def calendar():
    with open(os.path.join(HERE, 'contrib.json'), encoding='utf-8') as f:
        cal = json.load(f)['data']['user']['contributionsCollection']['contributionCalendar']
    weeks = [[(d['date'], d['contributionCount']) for d in w['contributionDays']] for w in cal['weeks']]
    return cal['totalContributions'], weeks


def garden(t):
    P = PAL[t]; i = f'gd{t[0]}'
    total, weeks = calendar()
    sums = [sum(c for _, c in w) for w in weeks]
    mx = max(sums) or 1
    pitch = 17.2; x0 = (W - pitch * (len(weeks) - 1)) / 2; yg = 132
    o = [f'<path class="st" pathLength="1" d="M{x0-12:.1f} {yg} L{W-x0+12:.1f} {yg}" stroke="{P["soil"]}" stroke-width="2" stroke-linecap="round" style="animation-delay:.05s"/>']
    best = sums.index(mx)
    r = LCG(4)
    for c, s in enumerate(sums):
        x = x0 + c * pitch
        d = .2 + c * .035
        if s == 0:
            o.append(f'<path class="fd" d="M{x-2:.1f} {yg} L{x-1:.1f} {yg-4:.1f} M{x+1:.1f} {yg} L{x+2.5:.1f} {yg-3:.1f}" stroke="{P["soil"]}" stroke-width="1.4" stroke-linecap="round" style="animation-delay:{d:.2f}s"/>')
            continue
        o.append(sprout(P, x, yg, 16 + 84 * math.sqrt(s / mx), lean=(r.r() - .5) * 8, seed=c, d0=d, sw=1.5, leafmax=9, bud=(c == best), bud_r=3.8))
    prev = None
    for c, w in enumerate(weeks):
        m = int(w[0][0][5:7])
        if m != prev and c < len(weeks) - 2 and (prev is not None or w[0][0][8:10] <= '07'):
            o.append(T(x0 - 4 + c * pitch, yg + 18, f'{m}월', 11, P['sub']))
        prev = m
    o.append(T(x0 - 12, yg + 44, f'지난 1년 기여 {total}회 · 한 주에 한 포기, 기여가 많은 주일수록 크게 자랍니다', 12, P['sub'], cls='r', d=.3))
    return svg(i, W, yg + 52, o, f'주간 새싹 정원, 지난 1년 기여 {total}회')


# ------------------------------------------------------------------ F1 푸터
def footer(t):
    P = PAL[t]; i = f'ft{t[0]}'; yg = 58
    o = [f'<path class="st" pathLength="1" d="M8 {yg} L{W-8} {yg}" stroke="{P["soil"]}" stroke-width="2" stroke-linecap="round" style="animation-delay:.05s"/>',
         tufts(P, 8, W - 8, yg, seed=31, step=30)]
    for k, (x, h) in enumerate([(468, 26), (492, 44), (516, 34), (536, 20)]):
        o.append(sprout(P, x, yg, h, lean=(k - 1.5) * 4, seed=k, d0=.3 + k * .12, sw=1.6, leafmax=10, bud=(k == 1), bud_r=3.5))
    o.append(T(8, yg + 22, f'{C.NAME} · {C.HANDLE}', 12, P['sub'], cls='r', d=.5))
    o.append(T(W - 8, yg + 22, C.ROLE, 12, P['sub'], anchor='end', cls='r', d=.5))
    return svg(i, W, yg + 30, o, '푸터')


TITLES = dict(about=('ABOUT', '소개'), stack=('TECH STACK', '기술'), projects=('PROJECTS', '대표 프로젝트'),
              more=('MORE', '그 밖의 프로젝트'), activity=('ACTIVITY', '활동과 자격'), garden=('CONTRIBUTIONS', '잔디'))
