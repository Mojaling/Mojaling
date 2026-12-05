# -*- coding: utf-8 -*-
"""Noto Sans KR 원본(가변 글꼴)에서 이 README에 쓰는 글자만 남긴 fonts/NotoSansKR-subset.ttf를 만든다.
data.py에 새 글자가 들어가 build.py가 '글꼴에 없는 글자'로 멈추면 한 번 실행한다.

  python scripts/make_font.py <NotoSansKR-VF.ttf 경로>
원본: https://fonts.google.com/noto/specimen/Noto+Sans+KR (SIL Open Font License 1.1, fonts/OFL.txt)
"""
import os
import sys

from fontTools import subset
from fontTools.ttLib import TTFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textpath  # noqa: E402


def main(src):
    textpath.set_font(src)
    import data as C
    import design as D
    chars = set(chr(c) for c in range(0x20, 0x7F))
    chars |= set('월회·→↓×–—“”‘’')
    svgs = [D.header, D.about, D.stack, D.activity, D.garden, D.footer]
    for t in ('light', 'dark'):
        for fn in svgs:
            chars |= textpath.chars_in(fn(t))
        for eng, kor in D.TITLES.values():
            chars |= textpath.chars_in(D.title(t, eng, kor, 'x'))
        for p in C.PROJECTS:
            chars |= textpath.chars_in(D.project(t, p))
        for k, s in enumerate(C.SIDE):
            chars |= textpath.chars_in(D.side(t, s, k))
    opt = subset.Options()
    opt.hinting = False
    opt.layout_features = ['*']  # 한국어 locl(좁은 가운뎃점)과 커닝을 브라우저처럼 쓰려고 남긴다
    opt.name_IDs = ['*']
    opt.notdef_outline = True
    font = TTFont(src)
    sub = subset.Subsetter(opt)
    sub.populate(unicodes=sorted(ord(c) for c in chars))
    sub.subset(font)
    out = os.path.join(HERE, 'fonts', 'NotoSansKR-subset.ttf')
    font.save(out)
    print(f'글자 {len(chars)}개, {os.path.getsize(out) // 1024} KB -> {out}')


if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else 'C:/Windows/Fonts/NotoSansKR-VF.ttf')
