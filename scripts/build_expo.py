"""Build expo.html: the 2.5D exhibition-hall prototype for the homepage.

The hall is an isometric floor plan drawn as inline SVG (no 3D library, no external art):
five halls, one per nav section, around a centre plaza. Abu walks from the entrance to the
hall you pick (js/expo.js) and a placard opens with three exhibits and a door into the section.
Without JavaScript every hall is a plain link.

Edit HALLS below and re-run: python3 scripts/build_expo.py
"""
from html import escape
from math import cos, radians
from pathlib import Path
from build_site_hubs import make, bi

ROOT = Path(__file__).resolve().parents[1]

# Isometric projection. One floor tile is T px; the floor is N x N tiles.
T, N = 40, 12
C, S = cos(radians(30)), 0.5
W, H = 900, 700          # viewBox
OX, OY = W / 2, 150      # screen position of the floor's back corner (0, 0, 0)


def P(x, y, z=0):
    return (OX + (x - y) * C * T, OY + (x + y) * S * T - z * T)


def pts(*ps):
    return ' '.join(f'{a:.1f},{b:.1f}' for a, b in (P(*p) for p in ps))


def poly(cls, *ps, extra=''):
    return f'<polygon class="{cls}" points="{pts(*ps)}"{extra}/>'


def box(x, y, z, dx, dy, dz, cls='bx'):
    """A box: top face plus the two faces the viewer sees (+x and +y)."""
    top = poly(cls + ' f-top', (x, y, z + dz), (x + dx, y, z + dz), (x + dx, y + dy, z + dz), (x, y + dy, z + dz))
    fy = poly(cls + ' f-l', (x, y + dy, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x, y + dy, z + dz))
    fx = poly(cls + ' f-r', (x + dx, y, z), (x + dx, y + dy, z), (x + dx, y + dy, z + dz), (x + dx, y, z + dz))
    return fy + fx + top


def line(cls, *ps):
    return f'<polyline class="{cls}" points="{pts(*ps)}"/>'


def plane_image(href, o, u, v, extra=''):
    """Image on a 3D parallelogram: origin o, edge vectors u (across) and v (down)."""
    ox, oy = P(*o)
    ux, uy = (a - b for a, b in zip(P(o[0] + u[0], o[1] + u[1], o[2] + u[2]), (ox, oy)))
    vx, vy = (a - b for a, b in zip(P(o[0] + v[0], o[1] + v[1], o[2] + v[2]), (ox, oy)))
    k = 100
    return (f'<image href="{href}" width="{k}" height="{k}" preserveAspectRatio="xMidYMid slice" '
            f'transform="matrix({ux/k:.4f} {uy/k:.4f} {vx/k:.4f} {vy/k:.4f} {ox:.1f} {oy:.1f})"{extra}/>')


def frame(o, u, v, cls='frame'):
    a = o
    b = tuple(p + q for p, q in zip(o, u))
    c = tuple(p + q + r for p, q, r in zip(o, u, v))
    d = tuple(p + q for p, q in zip(o, v))
    return poly(cls, a, b, c, d)


def tree(x, y, h=2.2, r=0.55):
    bx, by = P(x, y, 0.25)
    tx, ty = P(x, y, 0.25 + h)
    rw = r * T
    trunk = f'<line class="trunk" x1="{bx:.1f}" y1="{by:.1f}" x2="{bx:.1f}" y2="{by - 0.6*T:.1f}"/>'
    crown = (f'<path class="crown" d="M{tx:.1f},{ty:.1f} L{bx + rw:.1f},{by - 0.45*T:.1f} '
             f'Q{bx:.1f},{by - 0.25*T:.1f} {bx - rw:.1f},{by - 0.45*T:.1f} Z"/>')
    return f'<ellipse class="shadow" cx="{bx:.1f}" cy="{by:.1f}" rx="{rw*1.1:.1f}" ry="{rw*0.5:.1f}"/>' + trunk + crown


# The halls. Each: key, href, ink, tint, platform (x, y), labels, Abu's line, three exhibits.
HALLS = [
    dict(key='think', href='quant.html', ink='#2F6A8A', dark='#22506B', tint='#DCE8EF', at=(0.6, 0.6), stand=(4.5, 4.5),
         no='01', zh='研究', en='Think', sub_zh='量化观测站', sub_en='Quant observatory',
         lede_zh='在嘈杂的市场里找规律。先观察，再检验。', lede_en='Finding patterns in noisy markets. Observe first, then test.',
         say_zh='这里是我的观测站，盯着市场的噪声。', say_en='My observatory. I watch the market noise from here.',
         items=[('quant/etf-rotation.html', 'ETF Rotation', '动量与滚动验证', 'Momentum, walk-forward', None),
                ('quant/market-regimes.html', 'Market Regimes', 'GMM-HMM 状态识别', 'GMM-HMM regimes', None),
                ('quant/etf-monitor.html', 'ETF Monitor', '行情、回撤与因子', 'Prices, drawdowns, factors', None)],
         note_zh='研究记录，不构成投资建议。', note_en='Research notes, not investment advice.'),
    dict(key='build', href='products.html', ink='#4B5FA6', dark='#3A4C8C', tint='#E0E4F3', at=(7.8, 0.6), stand=(7.5, 4.5),
         no='02', zh='作品', en='Build', sub_zh='App 工作台', sub_en='App workbench',
         lede_zh='从生活里的小麻烦出发的真实产品。', lede_en='Real products that started from small, everyday friction.',
         say_zh='墙上这些都是我做的 App！', say_en='Every app on this wall is one I built!',
         items=[('products/readshot.html', 'ReadShot', '测试中 · Android', 'Testing · Android', 'assets/icons/icon-readshot.webp'),
                ('products/strideread.html', 'StrideRead', '开发中', 'Building', 'assets/icons/icon-strideread.webp'),
                ('products/photoflow.html', 'PhotoFlow', '源码已公开', 'Source released', 'assets/icons/icon-photoflow.webp')]),
    dict(key='life', href='journal.html', ink='#6E8B62', dark='#4F6A45', tint='#E1EADB', at=(0.6, 7.8), stand=(4.5, 7.5),
         no='03', zh='生活', en='Life', sub_zh='户外与足迹', sub_en='Trails & footprints',
         lede_zh='关掉电脑，去看看世界。走过的路，闹过的笑话。', lede_en='Close the laptop. Go see the world: roads walked, times I got it wrong.',
         say_zh='关掉电脑，出去走走吧。', say_en='Close the laptop. Let\u2019s go outside.',
         items=[('journal.html#map', '足迹地图|Footprint map', '从德州到加州', 'Texas to California', 'assets/journal/yosemite.webp'),
                ('field-notes/002-road-test-three-tries.html', '路考三次才过|Three tries at the road test', 'My Bugs · 002', 'My Bugs · 002', None),
                ('field-notes/003-big-bend-mattress.html', 'Big Bend 的银河|Big Bend under the Milky Way', 'My Bugs · 003', 'My Bugs · 003', None)]),
    dict(key='create', href='podcast.html', ink='#E97845', dark='#B24E22', tint='#F8DCCB', at=(7.8, 7.8), stand=(7.5, 9.8),
         no='04', zh='创作', en='Create', sub_zh='播客与书房', sub_en='Podcast & writing room',
         lede_zh='播客、一本还在写的书，和 Field Notes。', lede_en='A podcast, a book still being written, and field notes.',
         say_zh='麦克风开着呢，进来听一期？', say_en='The mic is on. Want to hear an episode?',
         items=[('podcast.html', '播客：大不了就出个 Bug|Podcast', '已更新到 E23', 'Up to episode E23', 'assets/podcast/podcast-cover.webp'),
                ('book.html', '书：大不了就出个 Bug|The book', '在线读 · PDF · EPUB', 'Read online · PDF · EPUB', 'assets/books/restart-cover.webp'),
                ('field-notes.html', 'Field Notes', '想做什么 → 学到了什么', 'What I wanted → what I learned', None)]),
    dict(key='about', href='about.html', ink='#A98256', dark='#7E5D36', tint='#EFE3D1', at=(5.2, 5.2), stand=(6.0, 7.3),
         no='05', zh='关于', en='About', sub_zh='服务台', sub_en='Info desk',
         lede_zh='一个程序员的人生实验室。认真折腾，允许出错。', lede_en='A programmer\u2019s life lab. Tinker seriously; mistakes allowed.',
         say_zh='这是我！有问题来服务台问。', say_en='That\u2019s me! Questions go to the info desk.',
         items=[('about.html', '关于阿布|About Abu', '从德州到加州的故事', 'From Texas to California', 'assets/brand/abu/abu-avatar.webp'),
                ('now.html', '现在|Now', '最近在忙什么', 'What I\u2019m up to lately', None),
                ('mailto:hello.worstcaseabug@gmail.com', '写信给我|Email me', '想法、反馈或打个招呼', 'Ideas, feedback or hello', None)]),
]
HUB = (6.0, 7.3)
GATE = (6.0, 12.6)
SIZE = 3.6
START = (6.0, 10.9)


def hall_props(h):
    k = h['key']
    x, y = h['at']
    out, imgs = [], []
    if k == 'think':
        tw, th = 1.4, 1.9
        out.append(box(1.3, 1.3, 0.25, tw, tw, th, 'bx tower'))
        cx, cy = P(1.3 + tw / 2, 1.3 + tw / 2, 0.25 + th)
        rx = tw * C * T
        out.append(f'<path class="dome" d="M{cx-rx:.1f},{cy:.1f} a{rx:.1f},{rx*0.58:.1f} 0 0 0 {2*rx:.1f},0 '
                   f'a{rx:.1f},{rx*0.95:.1f} 0 0 0 {-2*rx:.1f},0z"/>')
        tx, ty = cx + 0.2 * rx, cy - 0.55 * rx
        out.append(f'<line class="scope" x1="{tx:.1f}" y1="{ty:.1f}" x2="{tx + 0.9*T:.1f}" y2="{ty - 0.75*T:.1f}"/>')
        # chart board on the back wall (y = 0)
        out.append(frame((2.9, 0.02, 2.5), (1.9, 0, 0), (0, 0, -1.6), 'board'))
        series = [0.3, 0.45, 0.35, 0.7, 0.6, 0.9, 0.8, 1.15, 1.0, 1.3]
        out.append(line('chart', *[(3.05 + i * 0.18, 0.03, 1.1 + v * 0.9) for i, v in enumerate(series)]))
        out.append(line('chart-axis', (3.05, 0.03, 2.35), (3.05, 0.03, 1.05), (4.7, 0.03, 1.05)))
    elif k == 'build':
        out.append(box(8.4, 1.0, 0.25, 2.4, 1.0, 0.8, 'bx desk'))
        out.append(box(9.2, 1.25, 1.05, 0.9, 0.55, 0.05, 'bx laptop'))
        out.append(frame((9.2, 1.25, 1.1), (0.9, 0, 0), (0, -0.05, 0.6), 'screen'))
        for i, (_, _, _, _, icon) in enumerate(h['items']):
            o, u, v = (8.1 + i * 1.2, 0.02, 2.55), (1.0, 0, 0), (0, 0, -1.0)
            out.append(frame(o, u, v, 'frame'))
            imgs.append(plane_image(icon, o, u, v))
    elif k == 'life':
        # postcards on the back-left wall (x = 0)
        for i, src in enumerate(['assets/journal/yosemite.webp', 'assets/journal/grand-canyon.webp']):
            o, u, v = (0.02, 7.0 + i * 2.1, 2.6), (0, 1.7, 0), (0, 0, -1.15)
            out.append(frame(o, u, v, 'frame'))
            imgs.append(plane_image(src, o, u, v))
        for tx, ty, th in [(1.3, 9.6, 2.4), (1.2, 10.8, 1.9), (2.3, 10.7, 2.8), (2.0, 8.6, 1.7)]:
            out.append(tree(tx, ty, th))
    elif k == 'create':
        out.append(box(8.2, 8.2, 0.25, 2.9, 2.9, 0.35, 'bx stage'))
        # mic stand
        mx, my = P(9.3, 9.3, 0.6)
        out.append(f'<line class="mic" x1="{mx:.1f}" y1="{my:.1f}" x2="{mx:.1f}" y2="{my - 1.5*T:.1f}"/>'
                   f'<ellipse class="mic-base" cx="{mx:.1f}" cy="{my:.1f}" rx="10" ry="4"/>'
                   f'<rect class="mic-head" x="{mx - 6:.1f}" y="{my - 1.5*T - 18:.1f}" width="12" height="20" rx="6"/>')
        # podcast cover on an easel, book cover on another
        for (src, o, u, v) in [('assets/podcast/podcast-cover.webp', (10.6, 8.4, 2.0), (0, 1.25, 0), (0, 0, -1.25)),
                               ('assets/books/restart-cover.webp', (8.4, 8.5, 2.0), (1.0, 0, 0), (0, 0, -1.25))]:
            foot = tuple(p + q for p, q in zip(o, v))
            out.append(line('easel', (o[0] + u[0] / 2, o[1] + u[1] / 2, o[2] + 0.25), (foot[0], foot[1], 0.25)))
            out.append(frame(o, u, v, 'frame'))
            imgs.append(plane_image(src, o, u, v))
    elif k == 'about':
        cx, cy = P(6.0, 6.0, 0.02)
        r = 1.45 * T
        out.append(f'<ellipse class="rug" cx="{cx:.1f}" cy="{cy:.1f}" rx="{r*C*1.4:.1f}" ry="{r*0.7:.1f}"/>')
        out.append(box(5.4, 5.4, 0, 1.2, 1.2, 0.8, 'bx kiosk'))
        o, u, v = (5.5, 6.6, 2.1), (1.0, 0, 0), (0, 0, -1.2)
        out.append(frame(o, u, v, 'frame'))
        imgs.append(plane_image('assets/brand/abu/abu-portrait.webp', o, u, v))
    return ''.join(out), ''.join(imgs)


def hall(h):
    x, y = h['at']
    platform = '' if h['key'] == 'about' else box(x, y, 0, SIZE, SIZE, 0.25, 'bx platform')
    shapes, imgs = hall_props(h)
    label = f'{h["en"]} · {h["zh"]}'
    return (f'<a class="expo-hall" data-hall="{h["key"]}" href="{h["href"]}" style="--ink:{h["ink"]};--tint:{h["tint"]};--dark:{h["dark"]}" '
            f'aria-label="{label}"><g class="hall-shapes" filter="url(#hand)">{platform}{shapes}</g><g class="hall-imgs">{imgs}</g></a>')


def floor():
    out = []
    # back walls
    out.append(poly('wall wall-l', (0, 0, 0), (0, N, 0), (0, N, 3), (0, 0, 3)))
    out.append(poly('wall wall-r', (0, 0, 0), (N, 0, 0), (N, 0, 3), (0, 0, 3)))
    out.append(line('wall-cap', (0, N, 3), (0, 0, 3), (N, 0, 3)))
    # slab
    out.append(poly('slab f-l', (0, N, 0), (N, N, 0), (N, N, -0.4), (0, N, -0.4)))
    out.append(poly('slab f-r', (N, 0, 0), (N, N, 0), (N, N, -0.4), (N, 0, -0.4)))
    out.append(poly('floor', (0, 0, 0), (N, 0, 0), (N, N, 0), (0, N, 0)))
    for i in range(1, N):
        out.append(line('grid', (i, 0, 0), (i, N, 0)))
        out.append(line('grid', (0, i, 0), (N, i, 0)))
    return ''.join(out)


def paths():
    out = [line('path', (GATE[0], GATE[1], 0.02), HUB)]
    for h in HALLS:
        if h['key'] == 'about':
            continue
        out.append(line('path', HUB, (h['stand'][0], h['stand'][1], 0.02)))
    return ''.join(out)


def gate():
    a, b = (5.0, N, 0), (7.0, N, 0)
    posts = box(4.7, N - 0.1, 0, 0.3, 0.3, 2.3, 'bx post') + box(7.0, N - 0.1, 0, 0.3, 0.3, 2.3, 'bx post')
    banner = poly('banner', (4.8, N + 0.05, 2.5), (7.2, N + 0.05, 2.5), (7.2, N + 0.05, 1.8), (4.8, N + 0.05, 1.8))
    ox, oy = P(4.95, N + 0.05, 2.05)
    text = (f'<text class="banner-text" transform="matrix({C:.3f} {S:.3f} 0 1 {ox:.1f} {oy:.1f})">worstCase<tspan class="b">Abug</tspan> EXPO</text>')
    return f'<g filter="url(#hand)">{posts}{banner}</g>{text}'


def svg():
    order = ['think', 'life', 'build', 'about', 'create']
    halls = {h['key']: h for h in HALLS}
    defs = ('<defs><filter id="hand" x="-5%" y="-5%" width="110%" height="110%"><feTurbulence type="fractalNoise" baseFrequency="0.035" numOctaves="2" seed="7"/>'
            '<feDisplacementMap in="SourceGraphic" scale="2.6"/></filter></defs>')
    body = floor() + paths() + ''.join(hall(halls[k]) for k in order) + gate()
    return (f'<svg class="expo-svg" viewBox="0 0 {W} {H}" role="group" aria-label="Exhibition hall map">{defs}{body}</svg>')


def pct(p):
    return f'left:{p[0] / W * 100:.2f}%;top:{p[1] / H * 100:.2f}%'


def two(s):
    return s.split('|') if '|' in s else (s, s)


def pins():
    out = []
    for h in HALLS:
        x, y = h['at']
        if h['key'] == 'about':
            p = P(7.0, 5.3, 0.5)
        else:
            p = P(x + SIZE * 0.72, y + SIZE * 0.72, 0.9)
        out.append(f'<a class="expo-pin" data-hall="{h["key"]}" href="{h["href"]}" style="{pct(p)};--ink:{h["ink"]};--tint:{h["tint"]}">'
                   f'<span class="expo-pin-no">{h["no"]}</span><span class="expo-pin-name">{bi(h["zh"], h["en"])}</span>'
                   f'<span class="expo-pin-sub">{bi(h["sub_zh"], h["sub_en"])}</span></a>')
    return ''.join(out)


def placards():
    out = []
    for h in HALLS:
        items = ''
        for href, name, mz, me, img in h['items']:
            nz, ne = two(name)
            thumb = (f'<img src="{img}" width="48" height="48" alt="" loading="lazy"/>' if img
                     else f'<span class="expo-dot" aria-hidden="true"></span>')
            items += (f'<li><a href="{href}">{thumb}<span><b>{bi(nz, ne)}</b><small>{bi(mz, me)}</small></span></a></li>')
        note = f'<p class="expo-card-note">{bi(h["note_zh"], h["note_en"])}</p>' if h.get('note_zh') else ''
        out.append(
            f'<article class="expo-card" data-card="{h["key"]}" style="--ink:{h["ink"]};--tint:{h["tint"]};--dark:{h["dark"]}" hidden>'
            f'<button class="expo-card-close" type="button" data-close aria-label="Close">×</button>'
            f'<p class="expo-card-kicker">HALL {h["no"]} · {h["en"].upper()}</p>'
            f'<h2>{bi(h["zh"] + " · " + h["sub_zh"], h["en"] + " · " + h["sub_en"])}</h2>'
            f'<p class="expo-card-lede">{bi(h["lede_zh"], h["lede_en"])}</p>'
            f'<ul class="expo-card-items">{items}</ul>{note}'
            f'<a class="wc-button expo-card-go" href="{h["href"]}">{bi("走进展厅", "Enter the hall")} <span aria-hidden="true">→</span></a>'
            f'</article>')
    return ''.join(out)


def three_d():
    """The 3D hall (js/expo3d.js). Hidden until WebGL starts; the SVG map above is the fallback."""
    pins3 = ''.join(
        f'<a class="expo-pin expo-pin3d" data-pin3d data-hall="{h["key"]}" href="{h["href"]}" style="--ink:{h["ink"]};--tint:{h["tint"]}">'
        f'<span class="expo-pin-no">{h["no"]}</span><span class="expo-pin-name">{bi(h["zh"], h["en"])}</span>'
        f'<span class="expo-pin-sub">{bi(h["sub_zh"], h["sub_en"])}</span></a>' for h in HALLS)
    return ('<div class="expo-3d" data-expo3d hidden><div class="expo-3d-viewport" data-viewport></div>' + pins3 +
            '<div class="expo-abu3d" aria-hidden="true"><span class="expo-bubble" data-bubble3d></span></div>'
            '<p class="expo-3d-hint">' + bi('拖动旋转 · 双指或 +/− 缩放 · 点展台', 'Drag to turn · pinch or +/− to zoom · tap a hall') + '</p>'
            '<div class="expo-3d-zoom"><button type="button" data-zoom-in aria-label="Zoom in">+</button><button type="button" data-zoom-out aria-label="Zoom out">−</button></div>'
            '<button class="expo-3d-reset" type="button" data-reset>' + bi('回到入口', 'Back to the entrance') + '</button></div>')


def guide():
    rows = ''
    for h in HALLS:
        rows += (f'<li><a href="{h["href"]}" style="--ink:{h["ink"]};--tint:{h["tint"]}"><span class="expo-guide-no">{h["no"]}</span>'
                 f'<span><b>{bi(h["zh"], h["en"])}</b> <small>{bi(h["sub_zh"], h["sub_en"])}</small><br/>{bi(h["lede_zh"], h["lede_en"])}</span>'
                 f'<span aria-hidden="true">→</span></a></li>')
    return rows


def lines_json():
    import json
    data = {h['key']: {'zh': h['say_zh'], 'en': h['say_en'], 'stand': [round(v, 2) for v in P(*h['stand'])]} for h in HALLS}
    data['_hub'] = {'stand': [round(v, 2) for v in P(*HUB)]}
    data['_gate'] = {'stand': [round(v, 2) for v in P(*START)], 'zh': '欢迎光临！点一个展厅，我带你过去。', 'en': 'Welcome! Pick a hall and I\u2019ll walk you there.'}
    data['_size'] = [W, H]
    return escape(json.dumps(data, ensure_ascii=False), quote=True)


def build():
    gx, gy = P(*START)
    body = (
        '<div class="expo">'
        '<header class="expo-head"><p class="wc-kicker">worstCaseAbug Expo · ' + bi('原型', 'prototype') + '</p>'
        '<h1>' + bi('欢迎来逛阿布的展览馆。', 'Welcome to Abu\u2019s little expo.') + '</h1>'
        '<p class="wc-hero-lede">' + bi('五个展厅，装着我的生活、作品、研究和创作。点一个展厅，阿布带你过去。',
                                         'Five halls for my life, things I build, research and writing. Pick one and Abu will walk you there.') + '</p></header>'
        '<div class="expo-stage">'
        f'<div class="expo-map" data-expo data-lines="{lines_json()}">'
        + svg() + pins() +
        f'<div class="expo-abu" data-abu style="{pct((gx, gy))}" aria-hidden="true">'
        '<span class="expo-bubble" data-bubble>' + bi('欢迎光临！点一个展厅，我带你过去。', 'Welcome! Pick a hall and I\u2019ll walk you there.') + '</span>'
        '<img src="assets/brand/abu/abu-avatar.webp" width="96" height="96" alt=""/><i class="expo-abu-shadow"></i></div>'
        '</div>'
        + three_d() +
        '<div class="expo-cards" data-cards aria-live="polite">' + placards() + '</div>'
        '</div>'
        '<section class="expo-guide" aria-labelledby="expo-guide-title"><p class="wc-kicker" id="expo-guide-title">' + bi('展厅导览', 'Floor guide') + '</p>'
        '<ol>' + guide() + '</ol></section>'
        '</div>'
    )
    make('expo.html', 'expo', '展览馆', 'Expo', body)
    page = ROOT / 'expo.html'
    html = page.read_text()
    css = '<link href="css/expo.css?v=20261221-p4" rel="stylesheet"/>'
    js = ('<script defer="" src="js/expo.js?v=20261219-p2"></script>'
          '<script type="module" src="js/expo3d.js?v=20261221-p4"></script>')
    if 'css/expo.css' not in html:
        html = html.replace('</head>', css + js + '</head>', 1)
    page.write_text(html)


if __name__ == '__main__':
    build()
