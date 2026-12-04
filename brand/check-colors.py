#!/usr/bin/env python3
"""홀덤메이트 색 검사 (specs/common-brand-colors.md R7)

    python3 brand/check-colors.py

1. 4개 HTML 파일에서 R5 예외(<meta name="theme-color">) 외의 색 값(hex·rgb(·rgba() 위치
2. 페이지에서 쓰는 var(--…)·getPropertyValue('--…') 중 tokens.css나 그 페이지에 정의되지 않은 변수
3. (D2) CSS `color:` 속성에 --color-primary(하늘색)를 쓴 곳
4. 역할 토큰 대비 (WCAG 2.1, 4.5:1 이상)
문제가 하나라도 있으면 종료 코드 1. 색 관련 작업 후 이 스크립트를 통과시킨다.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ['index.html', 'pushfold-chart.html', 'hand-ranking.html', 'deal-calculator.html']
TOKENS = os.path.join(ROOT, 'brand', 'tokens.css')

# 색 값: hex(3·4·6·8자리) / rgb( / rgba(. HTML 숫자 엔티티(&#8592;)는 제외
HEX = re.compile(r'(?<![&\w])#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{4}|[0-9a-fA-F]{3})(?![0-9a-zA-Z_-])')
RGB = re.compile(r'\brgba?\(')
DEF = re.compile(r'(--[a-zA-Z0-9_-]+)\s*:')
USE = re.compile(r'var\(\s*(--[a-zA-Z0-9_-]+)|getPropertyValue\(\s*[\'"](--[a-zA-Z0-9_-]+)')
COLOR_PRIMARY_TEXT = re.compile(r'(?<![\w-])color\s*:\s*var\(\s*--color-primary\s*\)')
ID = re.compile(r'\bid\s*=\s*["\']([^"\']+)["\']')


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def token_values():
    """tokens.css를 풀어 --이름 → 최종 hex."""
    raw = dict(re.findall(r'(--[\w-]+)\s*:\s*([^;]+);', read(TOKENS)))

    def resolve(name, depth=0):
        v = raw[name].strip()
        m = re.fullmatch(r'var\((--[\w-]+)\)', v)
        return resolve(m.group(1), depth + 1) if m and depth < 10 else v
    return {k: resolve(k) for k in raw}


def lum(hexc):
    h = hexc.lstrip('#')
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def main():
    problems = 0
    tokens_src = read(TOKENS)
    token_defs = set(DEF.findall(tokens_src))

    print('[1] R5 예외 외 색 값')
    for page in PAGES:
        src = read(os.path.join(ROOT, page))
        ids = set(ID.findall(src))
        hits = []
        for n, line in enumerate(src.split('\n'), 1):
            if 'name="theme-color"' in line:  # R5 예외
                continue
            for m in HEX.finditer(line):
                if m.group(0)[1:] in ids:  # #id 선택자
                    continue
                hits.append((n, m.group(0), line.strip()[:110]))
            for m in RGB.finditer(line):
                hits.append((n, m.group(0), line.strip()[:110]))
        problems += len(hits)
        print(f'  {page}: {len(hits)}건')
        for n, v, l in hits:
            print(f'    {page}:{n}  {v}  | {l}')

    print('\n[2] 정의 안 된 변수')
    for page in PAGES:
        src = read(os.path.join(ROOT, page))
        defined = token_defs | set(DEF.findall(src))
        used = {a or b for a, b in USE.findall(src)}
        missing = sorted(used - defined)
        problems += len(missing)
        print(f'  {page}: {len(missing)}건' + (' — ' + ', '.join(missing) if missing else ''))

    print('\n[3] D2: color: var(--color-primary) (하늘색 글자)')
    for page in PAGES:
        src = read(os.path.join(ROOT, page))
        lines = [n for n, line in enumerate(src.split('\n'), 1) if COLOR_PRIMARY_TEXT.search(line)]
        problems += len(lines)
        print(f'  {page}: {len(lines)}건' + (' — 줄 ' + ', '.join(map(str, lines)) if lines else ''))

    print('\n[4] 역할 토큰 대비 (4.5:1 이상)')
    tv = token_values()
    pairs = [('--color-text', '--color-bg'), ('--color-text-muted', '--color-bg'),
             ('--color-positive', '--color-bg'), ('--color-negative', '--color-bg'),
             ('--color-text', '--color-surface'), ('--color-text-muted', '--color-surface'),
             ('--color-positive', '--color-surface'), ('--color-negative', '--color-surface'),
             ('--color-on-strong', '--color-strong'), ('--color-on-disabled', '--color-disabled'),
             ('--color-on-primary', '--color-primary'), ('--color-on-secondary', '--color-secondary'),
             ('--color-warning', '--color-warning-soft')]
    for fg, bg in pairs:
        r = contrast(tv[fg], tv[bg])
        ok = r >= 4.5
        problems += 0 if ok else 1
        print(f'  {"OK  " if ok else "FAIL"} {fg} {tv[fg]} on {bg} {tv[bg]} = {r:.2f}:1')

    print('\n' + ('통과' if problems == 0 else f'문제 {problems}건'))
    return 0 if problems == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
