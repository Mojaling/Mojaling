# -*- coding: utf-8 -*-
"""SVG의 <text>를 글꼴 윤곽선(<path>)으로 바꾼다.

GitHub는 README의 SVG를 <img>로 그려서 웹폰트를 불러오지 못한다. 그래서 글자를 도형으로 바꿔 넣어
어느 기기에서나 같게 보이게 한다. 글자 배치는 HarfBuzz로 브라우저와 같게(한국어 locl, 커닝) 계산하고,
윤곽선은 fontTools로 뽑는다. 글꼴은 Noto Sans KR(SIL OFL 1.1, fonts/OFL.txt)에서 이 README에 쓰는
글자만 남긴 fonts/NotoSansKR-subset.ttf다.
"""
import os
import re
from xml.etree import ElementTree as ET

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

SVG = 'http://www.w3.org/2000/svg'
XL = 'http://www.w3.org/1999/xlink'
ET.register_namespace('', SVG)
ET.register_namespace('xlink', XL)

HERE = os.path.dirname(os.path.abspath(__file__))
_font_path = os.path.join(HERE, 'fonts', 'NotoSansKR-subset.ttf')
_inst = {}
LANG = 'ko'


def set_font(path):
    """글꼴 파일을 바꾼다(줄인 글꼴을 새로 만들 때 원본 글꼴로 폭을 재려고 쓴다)."""
    global _font_path
    _font_path = path
    _inst.clear()


def _get(w):
    w = int(w)
    if w not in _inst:
        f = instancer.instantiateVariableFont(TTFont(_font_path), {'wght': w})
        hf = hb.Font(hb.Face(hb.Blob.from_file_path(_font_path)))
        hf.set_variations({'wght': w})
        _inst[w] = dict(hb=hf, order=f.getGlyphOrder(), upm=f['head'].unitsPerEm, gs=f.getGlyphSet(), paths={})
    return _inst[w]


def _shape(s, w):
    """글자열을 (글리프 번호, 전진 폭, x 어긋남, y 어긋남) 목록으로. 단위는 글꼴 단위."""
    I = _get(w)
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    buf.language = LANG
    hb.shape(I['hb'], buf, {})
    out = []
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        if info.codepoint == 0:
            ch = s[info.cluster]
            raise KeyError(f'글꼴에 없는 글자: {ch!r} (U+{ord(ch):04X}). scripts/make_font.py로 글꼴을 다시 줄이세요.')
        out.append((info.codepoint, pos.x_advance, pos.x_offset, pos.y_offset))
    return out


def measure(s, size, w=400, ls=0):
    """글자 폭(px). 공백은 브라우저처럼 한 칸으로 줄여서 잰다."""
    s = re.sub(r'\s+', ' ', s)
    if not s:
        return 0
    adv = sum(g[1] for g in _shape(s, w))
    return adv * size / _get(w)['upm'] + ls * len(s)


def _path_d(w, gid):
    I = _get(w)
    if gid not in I['paths']:
        pen = SVGPathPen(I['gs'])
        I['gs'][I['order'][gid]].draw(pen)
        # 글꼴 단위(1000)에서 정수로 반올림해도 15px 글자 기준 0.01px 차이라 눈에 안 보인다. 파일은 크게 준다.
        d = re.sub(r'-?\d+(?:\.\d+)?', lambda m: str(int(round(float(m.group())))), pen.getCommands())
        I['paths'][gid] = re.sub(r' (-)', r'\1', d)
    return I['paths'][gid]


def _q(tag):
    return f'{{{SVG}}}{tag}'


def _runs(t):
    """<text>를 (글자, 굵기, 색) 조각으로 나누고, 브라우저처럼 연속 공백을 한 칸으로 줄인다."""
    base = int(t.get('font-weight', 400))
    raw = []
    if t.text:
        raw.append([t.text, base, None])
    for ts in t:
        if ts.tag != _q('tspan'):
            raise ValueError(f'<text> 안에 처리하지 못하는 요소: {ts.tag}')
        raw.append([ts.text or '', int(ts.get('font-weight', base)), ts.get('fill')])
        if ts.tail:
            raw.append([ts.tail, base, None])
    prev_space = True  # 맨 앞 공백은 버린다
    for r in raw:
        s = re.sub(r'\s+', ' ', r[0])
        if prev_space and s.startswith(' '):
            s = s[1:]
        if s:
            prev_space = s.endswith(' ')
        r[0] = s
    for r in reversed(raw):  # 맨 뒤 공백도 버린다
        if r[0]:
            r[0] = r[0].rstrip(' ')
            break
    return [r for r in raw if r[0]]


def convert(svg_text):
    root = ET.fromstring(svg_text)
    used = {}  # (굵기, 글리프 번호) -> id

    def gid(w, g):
        k = (w, g)
        if k not in used:
            used[k] = f'_{len(used):x}'
        return used[k]

    def replace(parent):
        for idx, ch in enumerate(list(parent)):
            if ch.tag == _q('text'):
                parent.remove(ch)
                parent.insert(idx, _text_to_g(ch, gid))
            else:
                replace(ch)

    replace(root)
    if used:
        defs = ET.Element(_q('defs'))
        for (w, g), i in sorted(used.items(), key=lambda kv: int(kv[1][1:], 16)):
            ET.SubElement(defs, _q('path'), {'id': i, 'd': _path_d(w, g)})
        pos = 1 if len(root) and root[0].tag == _q('style') else 0
        root.insert(pos, defs)
    out = ET.tostring(root, encoding='unicode')
    ET.fromstring(out)  # 다시 읽히는지 확인
    return out


def _num(v):
    return f'{v:.1f}'.rstrip('0').rstrip('.')


def _text_to_g(t, gid):
    x = float(t.get('x', 0))
    y = float(t.get('y', 0))
    size = float(t.get('font-size'))
    ls = float(t.get('letter-spacing', 0) or 0)
    anchor = t.get('text-anchor', 'start')
    runs = _runs(t)
    s = size / _get(400)['upm']
    total = sum(measure(txt, size, w, ls) for txt, w, _ in runs)
    x0 = x - total / 2 if anchor == 'middle' else x - total if anchor == 'end' else x
    attrs = {a: t.get(a) for a in ('class', 'style', 'opacity', 'fill') if t.get(a) is not None}
    outer = ET.Element(_q('g'), attrs)
    if t.tail:
        outer.tail = t.tail
    pen = x0
    for txt, w, fill in runs:
        box = outer if fill is None else ET.SubElement(outer, _q('g'), {'fill': fill})
        inner = ET.SubElement(box, _q('g'), {'transform': f'translate({pen:.2f} {y:.2f}) scale({s:.4f} {-s:.4f})'})
        cx = 0.0
        for g, adv, xo, yo in _shape(txt, w):
            if _path_d(w, g):
                a = {f'{{{XL}}}href': '#' + gid(w, g), 'x': _num(cx + xo)}
                if yo:
                    a['y'] = _num(yo)
                ET.SubElement(inner, _q('use'), a)
            cx += adv + ls / s
        pen += cx * s
    return outer


def chars_in(svg_text):
    """SVG 안 <text>에 쓰인 글자 모음(글꼴을 줄일 때 쓴다)."""
    root = ET.fromstring(svg_text)
    out = set()
    for t in root.iter(_q('text')):
        out.update(''.join(t.itertext()))
    return out
