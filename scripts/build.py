# -*- coding: utf-8 -*-
"""assets/*.svg(라이트·다크)와 README.md를 만든다.

  python scripts/build.py                 전체 다시 만들기 (data.VERSION 기준)
  python scripts/build.py --version b     노션 링크를 B판으로
  python scripts/build.py --garden --fetch  새싹 정원만, 기여 기록을 새로 받아서 (GitHub Actions가 매일 실행)
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import data as C      # noqa: E402
import design as D    # noqa: E402
import textpath       # noqa: E402

ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, 'assets')
LOGIN = C.HANDLE
QUERY = ('query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{'
         'totalContributions weeks{contributionDays{contributionCount date weekday}}}}}}')


def fetch():
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        token = subprocess.run(['gh', 'auth', 'token'], capture_output=True, text=True, check=True).stdout.strip()
    body = json.dumps({'query': QUERY, 'variables': {'login': LOGIN}}).encode()
    req = urllib.request.Request('https://api.github.com/graphql', data=body,
                                 headers={'Authorization': f'bearer {token}', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=30) as r:
        res = json.load(r)
    if 'errors' in res:
        raise SystemExit(f'GraphQL 오류: {res["errors"]}')
    with open(os.path.join(HERE, 'contrib.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(res, f, ensure_ascii=False)


def write(name, fn):
    os.makedirs(ASSETS, exist_ok=True)
    for t in ('light', 'dark'):
        out = textpath.convert(fn(t))
        with open(os.path.join(ASSETS, f'{name}-{t}.svg'), 'w', encoding='utf-8', newline='\n') as f:
            f.write(out)


def pic(name, alt, href=None):
    img = (f'<picture>\n  <source media="(prefers-color-scheme: dark)" srcset="assets/{name}-dark.svg">\n'
           f'  <img alt="{D.E(alt)}" src="assets/{name}-light.svg" width="100%">\n</picture>')
    return f'<a href="{href}">\n{img}\n</a>' if href else img


def link(item, v):
    return item.get(f'link_{v}', item['link']) if v != 'a' else item['link']


def readme(v):
    N = C.NOTION[v]
    P, S = C.PROJECTS, C.SIDE
    blocks = [
        '<!-- 이 파일은 scripts/build.py가 만듭니다. 글·숫자·링크는 scripts/data.py에서 고친 뒤 다시 만드세요. -->',
        pic('header', f'{C.NAME} @{C.HANDLE} · {C.ROLE} · {C.TAG1} {C.TAG2}'),
        pic('title-about', '소개'),
        pic('about', C.ABOUT + ' ' + ' / '.join(f'{a}: {b}' for a, b in C.STRENGTHS)),
        pic('title-stack', '기술'),
        pic('stack', ' / '.join(f'{cat}: ' + ', '.join(n for n, _ in items) for cat, items in C.STACK)),
        pic('title-projects', '대표 프로젝트'),
    ]
    for p in P:
        alt = f'{p["name"]} — {p["sub"]}. {p["meta"]}. ' + ' / '.join(f'{a} {b}' for a, b in p['metrics'])
        blocks.append(pic(f'project-{p["key"]}', alt, link(p, v)))
    blocks.append(pic('title-more', '그 밖의 프로젝트'))
    for k, s in enumerate(S):
        blocks.append(pic(f'more-{k + 1}', f'{s["name"]} — {s["sub"]}. {s["result"]}', link(s, v)))
    blocks += [
        pic('title-activity', '활동과 자격'),
        pic('activity', f'{C.EDU["full"]} {C.EDU["period"]}. ' + ' / '.join(f'{n} {r}' for n, r, *_ in C.CONTESTS)
            + '. 자격: ' + ', '.join(C.CERTS)),
        pic('title-garden', '잔디'),
        pic('garden', '주간 새싹 정원: 한 주에 한 포기, 기여가 많은 주일수록 크게 자랍니다'),
        pic('footer', f'{C.NAME} · {C.HANDLE}'),
        f'<p align="center"><a href="{N["port"]}">노션 포트폴리오</a> · <a href="{N["main"]}">프로젝트 정리 페이지</a></p>',
    ]
    with open(os.path.join(ROOT, 'README.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('\n\n'.join(blocks) + '\n')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--version', choices=['a', 'b'], default=C.VERSION)
    ap.add_argument('--garden', action='store_true', help='새싹 정원만 다시 만든다')
    ap.add_argument('--fetch', action='store_true', help='기여 기록을 GitHub에서 새로 받는다')
    a = ap.parse_args()
    if a.fetch:
        fetch()
    write('garden', D.garden)
    if a.garden:
        return
    write('header', D.header)
    for key, (eng, kor) in D.TITLES.items():
        write(f'title-{key}', lambda t, e=eng, k=kor, key=key: D.title(t, e, k, f't{key[:2]}{t[0]}'))
    write('about', D.about)
    write('stack', D.stack)
    for p in C.PROJECTS:
        write(f'project-{p["key"]}', lambda t, p=p: D.project(t, p))
    for k, s in enumerate(C.SIDE):
        write(f'more-{k + 1}', lambda t, s=s, k=k: D.side(t, s, k))
    write('activity', D.activity)
    write('footer', D.footer)
    readme(a.version)


if __name__ == '__main__':
    main()
