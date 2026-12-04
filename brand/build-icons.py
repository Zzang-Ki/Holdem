#!/usr/bin/env python3
"""홀덤메이트 로고 파생 파일 생성기 (specs/common-brand-logo.md R2)

원본 brand/source/*.png 4종에서 페이지가 쓰는 파생 파일(icons/*.png, favicon.ico)을 만든다.
원본이 바뀌면 이 스크립트를 다시 돌리면 된다.

    pip install "pillow>=10.3"   # ImageMath.lambda_eval 사용
    python3 brand/build-icons.py

처리 순서 (원본마다): 투명 영역 노이즈 제거 → 공식 색 recolor → trim → 리사이즈
마지막에 검증 리포트(크기·용량·투명 픽셀·대표색·maskable 안전 영역·og 가운데 영역)를 출력하고,
하나라도 어긋나면 0이 아닌 종료 코드로 끝난다.
"""
import os
import sys
from collections import Counter

from PIL import Image, ImageMath

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, 'brand', 'source')
OUT = os.path.join(ROOT, 'icons')

# ── 공식 브랜드 컬러 (specs/common-brand-colors.md R2 1층과 같은 값) ──
BRAND_PRIMARY = (0x76, 0xAF, 0xE8)    # Soft Sky Blue
BRAND_DARK = (0x15, 0x25, 0x38)       # Midnight Blue
BRAND_SECONDARY = (0x24, 0x36, 0x4B)  # Deep Navy
BRAND_LIGHT = (0xDC, 0xEE, 0xFF)      # Light Blue
WHITE = (0xFF, 0xFF, 0xFF)

NOISE_ALPHA = 32  # 알파 이 값 이하는 노이즈로 보고 0으로 지운다

# 원본별 (원본 색 대략값 → 공식 색). 대략값은 시작점일 뿐, 실제 대표색은 원본에서 뽑는다.
ICON_MAP = [((0x0F, 0x21, 0x36), BRAND_DARK),       # 배경
            ((0xCF, 0xE5, 0xFB), BRAND_LIGHT),      # H
            ((0x6A, 0xA6, 0xE5), BRAND_PRIMARY)]    # M
WORDMARK_MAP = [((0x19, 0x2B, 0x3F), BRAND_SECONDARY),  # Holdem
                ((0x53, 0x96, 0xE2), BRAND_PRIMARY)]    # Mates
SOURCES = {
    'rounded': ('hm-icon-rounded.png', ICON_MAP),
    'circle': ('hm-icon-circle.png', ICON_MAP),
    'stacked': ('hm-logo-stacked.png', WORDMARK_MAP),
    'horizontal': ('hm-logo-horizontal.png', WORDMARK_MAP),
}

LIMIT = 50 * 1024
LIMIT_OG = 150 * 1024


def hexc(c):
    return '#%02X%02X%02X' % tuple(c[:3])


def dist2(a, b):
    return (a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2


def nearest(c, colors):
    return min(range(len(colors)), key=lambda i: dist2(c, colors[i]))


def remove_noise(im):
    """알파 32 이하 픽셀을 완전 투명(0,0,0,0)으로."""
    r, g, b, a = im.split()
    mask = a.point(lambda v: 255 if v > NOISE_ALPHA else 0)
    clean = Image.new('RGBA', im.size, (0, 0, 0, 0))
    clean.paste(im, (0, 0), mask)
    return clean


def representatives(px, seeds):
    """seed(대략값)에 가장 가까운 픽셀끼리 묶고, 묶음마다 최빈색 군집(4단위 bin)의 평균을 대표색으로."""
    bins = [Counter() for _ in seeds]
    sums = [{} for _ in seeds]
    for (r, g, b, a), n in px.items():
        if a < 240:  # 대표색은 가장자리(반투명)를 빼고 속이 꽉 찬 픽셀로만 뽑는다
            continue
        i = nearest((r, g, b), seeds)
        key = (r >> 2, g >> 2, b >> 2)
        bins[i][key] += n
        s = sums[i].setdefault(key, [0, 0, 0])
        s[0] += r * n; s[1] += g * n; s[2] += b * n
    reps = []
    for i, seed in enumerate(seeds):
        key, n = bins[i].most_common(1)[0]
        s = sums[i][key]
        reps.append(tuple(round(v / n) for v in s))
    return reps


def recolor(im, mapping):
    """알파 32 초과 픽셀을 가장 가까운 원본 대표색으로 분류해 RGB만 공식 색으로 바꾼다 (알파 유지)."""
    seeds = [m[0] for m in mapping]
    official = [m[1] for m in mapping]
    px = Counter(p for p in im.getdata() if p[3] > NOISE_ALPHA)
    reps = representatives(px, seeds)
    cache = {}
    out = []
    for p in im.getdata():
        if p[3] <= NOISE_ALPHA:
            out.append((0, 0, 0, 0))
            continue
        rgb = p[:3]
        i = cache.get(rgb)
        if i is None:
            i = cache[rgb] = nearest(rgb, reps)
        out.append(official[i] + (p[3],))
    res = Image.new('RGBA', im.size)
    res.putdata(out)
    return res, list(zip(seeds, reps, official))


def load(name):
    fn, mapping = SOURCES[name]
    im = Image.open(os.path.join(SRC, fn)).convert('RGBA')
    im = remove_noise(im)                 # 1) 노이즈 제거
    im, table = recolor(im, mapping)      # 2) 공식 색 recolor (원본 해상도)
    im = im.crop(im.getchannel('A').getbbox())  # 3) trim
    return im, table


def resize_rgba(im, size):
    """RGBA 리사이즈를 float로 직접 계산한다 (알파 가중 = premultiplied, BOX = 면적 평균).
    Pillow 기본 RGBA 리사이즈는 8비트 premultiply 반올림 때문에 알파 254인 원본에서 색이 ±1씩 틀어져
    공식 색이 그대로 남지 않는다."""
    r, g, b, a = (ch.convert('F') for ch in im.split())
    A = a.resize(size, Image.BOX)
    out = []
    for c in (r, g, b):
        P = ImageMath.lambda_eval(lambda x: x['c'] * x['a'] / 255, c=c, a=a).resize(size, Image.BOX)
        rgb = ImageMath.lambda_eval(lambda x: x['P'] * 255 / x['max'](x['A'], 0.001) + 0.5, P=P, A=A)
        out.append(rgb.convert('L'))  # F→L은 0~255로 자르고 버림 (+0.5로 반올림)
    alpha = ImageMath.lambda_eval(lambda x: x['A'] + 0.5, A=A).convert('L')
    res = Image.merge('RGBA', out + [alpha])
    clear = alpha.point(lambda v: 255 if v == 0 else 0)  # 완전 투명 픽셀은 RGB도 0으로
    res.paste((0, 0, 0, 0), (0, 0), clear)
    return res


def fit(im, box_w, box_h):
    """비율 유지하며 box 안에 꽉 차게 리사이즈."""
    s = min(box_w / im.width, box_h / im.height)
    return resize_rgba(im, (max(1, round(im.width * s)), max(1, round(im.height * s))))


def solid(logo):
    """꽉 찬 바탕에 합성할 때만: 원본 그림 속 알파 254(AI 생성 흔적)를 255로 본다.
    안 그러면 바탕색이 0.4% 비쳐 공식 색이 1씩 어긋난다. 가장자리(250 미만)는 그대로."""
    r, g, b, a = logo.split()
    return Image.merge('RGBA', (r, g, b, a.point(lambda v: 255 if v >= 250 else v)))


def square(im, size, bg=None, scale=1.0):
    """정사각 캔버스 중앙 배치. bg가 있으면 그 색으로 꽉 채운 캔버스(RGB), 없으면 투명."""
    inner = round(size * scale)
    logo = fit(im, inner, inner)
    canvas = Image.new('RGBA', (size, size), (bg + (255,)) if bg else (0, 0, 0, 0))
    canvas.alpha_composite(solid(logo) if bg else logo, ((size - logo.width) // 2, (size - logo.height) // 2))
    return canvas.convert('RGB') if bg else canvas


def by_width(im, width):
    return resize_rgba(im, (width, round(im.height * width / im.width)))


def save_png(im, path, limit):
    im.save(path, optimize=True)
    if os.path.getsize(path) > limit:
        # 256색 양자화 (RGBA면 알파 유지)
        q = im.quantize(256, method=Image.Quantize.FASTOCTREE) if im.mode == 'RGBA' else im.quantize(256)
        q.save(path, optimize=True)
    return path


def build():
    src = {}
    for name in SOURCES:
        im, table = load(name)
        src[name] = im
        print(f'[recolor] {name}: trim {im.size}')
        for seed, rep, off in table:
            print(f'   대략 {hexc(seed)} → 실제 대표색 {hexc(rep)} → 공식 {hexc(off)}')

    os.makedirs(OUT, exist_ok=True)
    r = src['rounded']
    files = {}

    def out(fn, im, limit=LIMIT):
        p = os.path.join(OUT, fn)
        files[fn] = save_png(im, p, limit)

    out('icon-192.png', square(r, 192))
    out('icon-512.png', square(r, 512))
    out('icon-maskable-512.png', square(r, 512, bg=BRAND_DARK, scale=0.88))
    out('apple-touch-icon.png', square(r, 180, bg=BRAND_DARK, scale=1.0))
    out('favicon-32.png', square(r, 32))
    out('mark-circle.png', square(src['circle'], 96))
    out('logo-stacked.png', by_width(src['stacked'], 480))
    out('logo-horizontal.png', by_width(src['horizontal'], 400))

    og = Image.new('RGBA', (1200, 630), WHITE + (255,))
    logo = solid(by_width(src['stacked'], 520))
    og.alpha_composite(logo, ((1200 - logo.width) // 2, (630 - logo.height) // 2))
    out('og-image.png', og.convert('RGB'), LIMIT_OG)

    ico = os.path.join(ROOT, 'favicon.ico')
    frames = [square(r, s) for s in (48, 32, 16)]
    frames[0].save(ico, format='ICO', sizes=[(48, 48), (32, 32), (16, 16)], append_images=frames[1:])
    files['favicon.ico'] = ico
    return files


# ───────────────────────── 검증 ─────────────────────────
EXPECT = {
    'icon-192.png': ((192, 192), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'icon-512.png': ((512, 512), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'icon-maskable-512.png': ((512, 512), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'apple-touch-icon.png': ((180, 180), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'favicon-32.png': ((32, 32), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'mark-circle.png': ((96, 96), [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]),
    'logo-stacked.png': ((480, None), [BRAND_SECONDARY, BRAND_PRIMARY]),
    'logo-horizontal.png': ((400, None), [BRAND_SECONDARY, BRAND_PRIMARY]),
    'og-image.png': ((1200, 630), [BRAND_SECONDARY, BRAND_PRIMARY]),  # 흰 바탕 제외
}


def cluster_modes(im, colors, exclude=()):
    """불투명 픽셀(알파 250 이상 — 원본 그림 속 알파가 254라 그대로 유지됨)을 가장 가까운 공식 색으로
    묶고, 묶음마다 최빈색을 돌려준다. 공식 색과 같으면 recolor가 리사이즈 후에도 유지된 것."""
    im = im.convert('RGBA')
    groups = [Counter() for _ in colors]
    for p in im.getdata():
        if p[3] >= 250 and p[:3] not in exclude:
            groups[nearest(p[:3], colors)][p[:3]] += 1
    return [g.most_common(1)[0][0] if g else None for g in groups]


def verify(files):
    ok = True

    def check(cond, msg):
        nonlocal ok
        ok &= bool(cond)
        print(('  OK   ' if cond else '  FAIL ') + msg)

    print('\n[검증] 크기·용량·대표색')
    for fn, ((w, h), colors) in EXPECT.items():
        p = files[fn]
        im = Image.open(p)
        size = os.path.getsize(p)
        limit = LIMIT_OG if fn == 'og-image.png' else LIMIT
        check(im.width == w and (h is None or im.height == h),
              f'{fn}: {im.width}×{im.height}' + (f' (기대 {w}×{h})' if h else f' (기대 가로 {w})'))
        check(size <= limit, f'{fn}: {size / 1024:.1f}KB ≤ {limit // 1024}KB ({im.mode})')
        modes = cluster_modes(im, colors, exclude=(WHITE,) if fn == 'og-image.png' else ())
        check(modes == colors,
              f'{fn}: 대표색 {[hexc(c) if c else "-" for c in modes]} = 공식 {[hexc(c) for c in colors]}')

    ico = Image.open(files['favicon.ico'])
    sizes = sorted(ico.info.get('sizes', []))
    check(sizes == [(16, 16), (32, 32), (48, 48)], f'favicon.ico 크기 {sizes}')
    for s in sizes:
        ico.size = s
        fr = ico.copy().convert('RGBA')
        colors = [BRAND_DARK, BRAND_LIGHT, BRAND_PRIMARY]
        modes = cluster_modes(fr, colors)
        msg = f'favicon.ico {s[0]}px: 대표색 {[hexc(c) if c else "-" for c in modes]} = 공식'
        if s[0] < 32:  # 16px은 H·M 획이 1px 미만이라 순수 공식 색 픽셀이 나올 수 없다 → 참고로만 출력
            print('  INFO ' + msg + ' (16px은 획이 1px 미만이라 판정 제외)')
        else:
            check(modes == colors, msg)

    print('\n[검증] apple-touch-icon 투명 픽셀')
    at = Image.open(files['apple-touch-icon.png']).convert('RGBA')
    amin = at.getchannel('A').getextrema()[0]
    check(amin == 255, f'apple-touch-icon.png 알파 최솟값 {amin} (투명 픽셀 0개면 255)')

    print('\n[검증] maskable 안전 영역 (중심 반지름 205px)')
    mk = Image.open(files['icon-maskable-512.png']).convert('RGB')
    far, cnt = 0.0, 0
    for y in range(512):
        for x in range(512):
            c = mk.getpixel((x, y))
            if max(abs(c[i] - BRAND_DARK[i]) for i in range(3)) > 2:  # 네이비가 아닌 픽셀
                cnt += 1
                far = max(far, ((x - 255.5) ** 2 + (y - 255.5) ** 2) ** 0.5)
    check(far <= 205, f'네이비 아닌 픽셀 {cnt}개, 중심에서 가장 먼 거리 {far:.1f}px ≤ 205px')

    print('\n[검증] og-image 가운데 630×630')
    og = Image.open(files['og-image.png']).convert('RGB')
    diff = Image.eval(og, lambda v: 255 - v).getbbox()  # 흰색이 아닌 영역
    left, right = (1200 - 630) // 2, (1200 + 630) // 2
    check(diff and diff[0] >= left and diff[2] <= right,
          f'로고 영역 x {diff[0]}~{diff[2]}, y {diff[1]}~{diff[3]} ⊂ 가운데 x {left}~{right}')
    return ok


if __name__ == '__main__':
    files = build()
    sys.exit(0 if verify(files) else 1)
