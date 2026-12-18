# -*- coding: utf-8 -*-
"""
아나운서처럼 말하기 — 에셋 생성 스크립트
모든 SVG를 여기서 만든다. 값을 바꾸고 다시 돌리면 assets/ 아래가 갱신된다.
워드마크는 로컬 Noto Sans KR(OTF)을 fontTools로 윤곽선(path)으로 바꿔 넣는다.

실행: python3 gen.py   (fontTools 필요)
"""
import math, os, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
FONT_DIR = os.path.expanduser("~/Library/Fonts")

# ───────── 색 ─────────
C = dict(
    red="#D6283B", red_d="#FF6B78",       # 주 동작·내 위치 (앱 --red 와 같은 값)
    navy="#2457C5", navy_d="#7EA6FF",     # 목표 구간·통과 (앱 --blue 와 같은 값)
    deep="#13224D", deep2="#0C1633",      # 아이콘 바탕용 짙은 남색
    ink="#15171C", ink_d="#ECEEF2",
    mute="#5D6270", mute_d="#9AA0AD",
    line="#E3E4E8", line_d="#2C2F37",
    soft="#F3F4F6", soft_d="#1F2228",
    bg="#FFFFFF", bg_d="#121317",
    track="#DCE1EA",
    hl="#FFE94D",                          # 앱 --hl (강조 노랑) — 최상위 등급에만
)

def w(path, text):
    p = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        f.write(text)

def svg(vb, body, extra=""):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}"{extra}>\n{body}\n</svg>\n'

def P(cx, cy, r, deg):
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)

def arc(cx, cy, r, a0, a1):
    x0, y0 = P(cx, cy, r, a0); x1, y1 = P(cx, cy, r, a1)
    large = 1 if (a1 - a0) % 360 > 180 else 0
    return f"M{x0:.2f} {y0:.2f}A{r} {r} 0 {large} 1 {x1:.2f} {y1:.2f}"

# ───────── 글꼴 → 윤곽선 ─────────
_fonts = {}
def text_path(text, weight, size, x, y, tracking=0.0):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen
    fp = os.path.join(FONT_DIR, f"NotoSansKR-{weight}.otf")
    if fp not in _fonts:
        _fonts[fp] = TTFont(fp)
    f = _fonts[fp]
    gs = f.getGlyphSet(); cmap = f.getBestCmap(); upm = f["head"].unitsPerEm; hm = f["hmtx"]
    s = size / upm; pen = SVGPathPen(gs, lambda v: f"{v:.1f}".rstrip("0").rstrip(".")); cur = x
    for ch in text:
        g = cmap.get(ord(ch))
        if g is None:
            continue
        gs[g].draw(TransformPen(pen, (s, 0, 0, -s, cur, y)))
        cur += hm[g][0] * s + tracking
    return pen.getCommands(), cur - x - tracking

NAME = "아나운서처럼 말하기"
TAG = "30일 발성 훈련"

# ═════════ 1. 브랜드 시안 ═════════
# 모든 심볼은 100×100 상자 기준.

def sym_needle(track, band, needle, hub_in, gap=None, uid="a", ticks=None):
    """A안 — 바늘. 계기판 호 + 남색 목표 구간 + 빨간 바늘.
    gap: 바늘 둘레를 비워 둘 색(단색 버전용, None이면 겹쳐 그림)"""
    cx, cy, r, sw = 50, 67, 34, 11
    na = -84                                   # 바늘 각도 (위쪽 = -90)
    tx, ty = P(cx, cy, r + 6, na)
    needle_d = f"M{cx} {cy}L{tx:.2f} {ty:.2f}"
    body = ""
    if ticks:  # 큰 크기(앱 아이콘)에서만 쓰는 눈금
        for a in (-150, -120, -60, -30):
            x0, y0 = P(cx, cy, r + 10, a); x1, y1 = P(cx, cy, r + 14.5, a)
            body += f'<path d="M{x0:.2f} {y0:.2f}L{x1:.2f} {y1:.2f}" stroke="{ticks}" stroke-width="2.4" stroke-linecap="round"/>'
    if gap:
        body += (f'<mask id="m-{uid}" maskUnits="userSpaceOnUse" x="0" y="0" width="100" height="100">'
                 f'<rect width="100" height="100" fill="#fff"/>'
                 f'<path d="{needle_d}" stroke="black" stroke-width="13" stroke-linecap="round"/>'
                 f'<circle cx="{cx}" cy="{cy}" r="12" fill="black"/></mask>')
        body += f'<g mask="url(#m-{uid})">'
    body += f'<path d="{arc(cx, cy, r, -155, -25)}" fill="none" stroke="{track}" stroke-width="{sw}" stroke-linecap="round"/>'
    body += f'<path d="{arc(cx, cy, r, -97, -71)}" fill="none" stroke="{band}" stroke-width="{sw}"/>'
    if gap:
        body += "</g>"
    body += f'<path d="{needle_d}" fill="none" stroke="{needle}" stroke-width="6.5" stroke-linecap="round"/>'
    body += f'<circle cx="{cx}" cy="{cy}" r="8" fill="{needle}"/>'
    if hub_in:
        body += f'<circle cx="{cx}" cy="{cy}" r="2.8" fill="{hub_in}"/>'
    return body

def sym_onair(mic, wave, lamp, stand):
    """B안 — 온에어 마이크. 마이크 몸통 안에 음파 막대, 오른쪽 위 빨간 방송 표시등."""
    b = f'<rect x="37" y="14" width="26" height="44" rx="13" fill="{mic}"/>'
    xs = [44, 50, 56]; hs = [10, 20, 13]
    for x, h in zip(xs, hs):
        b += f'<path d="M{x} {36 - h/2}V{36 + h/2}" stroke="{wave}" stroke-width="3.6" stroke-linecap="round"/>'
    b += f'<path d="M28 44a22 22 0 0 0 44 0" fill="none" stroke="{stand}" stroke-width="6" stroke-linecap="round"/>'
    b += f'<path d="M50 66V82M39 84H61" fill="none" stroke="{stand}" stroke-width="6" stroke-linecap="round"/>'
    b += f'<circle cx="76" cy="20" r="7" fill="{lamp}"/>'
    return b

def sym_curve(bubble, band, curve, dot, dot_ring):
    """C안 — 말풍선 곡선. 말풍선 안 음높이 곡선이 목표 띠 안으로 들어오고, 끝에 빨간 점(나)."""
    b = f'<path d="M30 16H70A18 18 0 0 1 88 34V58A18 18 0 0 1 70 76H40L24 88V74.5A18 18 0 0 1 12 58V34A18 18 0 0 1 30 16Z" fill="{bubble}"/>'
    b += f'<rect x="22" y="40" width="56" height="12" rx="6" fill="{band}"/>'
    b += f'<path d="M23 60C31 60 31 30 40 30S48 48 56 46 62 46 68 46" fill="none" stroke="{curve}" stroke-width="5" stroke-linecap="round"/>'
    b += f'<circle cx="72" cy="46" r="6.5" fill="{dot}" stroke="{dot_ring}" stroke-width="2.5"/>'
    return b

CONCEPTS = {
    "a-needle": dict(
        name="A안 · 바늘", key="바늘",
        light=lambda: sym_needle(C["track"], C["navy"], C["red"], C["bg"]),
        dark=lambda: sym_needle("#2C3550", C["navy_d"], C["red_d"], C["bg_d"]),
        icon_bg=(C["deep"], C["deep2"]), scale=8.6, dy=34, ls=2.15,
        icon=lambda: sym_needle("rgba(255,255,255,0.2)", C["navy_d"], "#F2394D", C["deep"], ticks="rgba(255,255,255,0.32)"),
    ),
    "b-onair": dict(
        name="B안 · 온에어 마이크", key="온에어",
        light=lambda: sym_onair(C["navy"], "#FFFFFF", C["red"], C["navy"]),
        dark=lambda: sym_onair(C["navy_d"], C["bg_d"], C["red_d"], C["navy_d"]),
        icon_bg=(C["navy"], "#1B44A3"), scale=7.6, dy=0, ls=1.75,
        icon=lambda: sym_onair("#FFFFFF", C["navy"], C["red_d"], "#FFFFFF"),
    ),
    "c-curve": dict(
        name="C안 · 말풍선 곡선", key="곡선",
        light=lambda: sym_curve(C["navy"], "rgba(255,255,255,0.22)", "#FFFFFF", C["red"], "#FFFFFF"),
        dark=lambda: sym_curve(C["navy_d"], "rgba(18,19,23,0.25)", C["bg_d"], C["red_d"], C["bg_d"]),
        icon_bg=("#FFFFFF", "#EEF1F7"), scale=8.6, dy=-10, ls=1.75,
        icon=lambda: sym_curve(C["navy"], "rgba(255,255,255,0.22)", "#FFFFFF", C["red"], "#FFFFFF"),
    ),
}

def app_icon(sym_body, bg, scale=7.4, dy=0, rounded=False, uid="x"):
    """1024 정사각 아이콘. rounded=True면 미리보기용 둥근 모서리(스토어 제출본은 False)."""
    g0, g1 = bg
    t = 512 - 50 * scale
    clip = ' rx="230"' if rounded else ""
    return svg("0 0 1024 1024",
        f'<defs><linearGradient id="bg-{uid}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{g0}"/><stop offset="1" stop-color="{g1}"/></linearGradient></defs>'
        f'<rect width="1024" height="1024"{clip} fill="url(#bg-{uid})"/>'
        f'<g transform="translate({t:.1f} {t + dy:.1f}) scale({scale})">{sym_body}</g>')

def lockup(sym_body, ink, mute, accent=None, stacked=False, ls=1.7):
    if stacked:
        d1, w1 = text_path(NAME, "Black", 64, 0, 0)
        d2, w2 = text_path(TAG, "Medium", 30, 0, 0)
        W = max(w1, w2) + 40
        x1 = (W - w1) / 2; x2 = (W - w2) / 2
        d1, _ = text_path(NAME, "Black", 64, x1, 262)
        d2, _ = text_path(TAG, "Medium", 30, x2, 312)
        sx = W / 2 - 90
        body = f'<g transform="translate({sx:.1f} 0) scale(1.8)">{sym_body}</g>'
        body += f'<path d="{d1}" fill="{ink}"/><path d="{d2}" fill="{mute}"/>'
        return svg(f"0 0 {W:.0f} 330", body)
    tx = 87 * ls - 13 * ls + 26
    d1, w1 = text_path(NAME, "Black", 64, tx, 96)
    d2, w2 = text_path(TAG, "Medium", 28, tx + 2, 142)
    W = tx + max(w1, w2) + 20
    body = f'<g transform="translate({-13 * ls:.1f} {94 - 50 * ls:.1f}) scale({ls})">{sym_body}</g>'
    body += f'<path d="{d1}" fill="{ink}"/><path d="{d2}" fill="{mute}"/>'
    return svg(f"0 0 {W:.0f} 160", body)

for key, cdef in CONCEPTS.items():
    base = f"brand/{key}"
    w(f"{base}/symbol.svg", svg("0 0 100 100", cdef["light"]()))
    w(f"{base}/symbol-dark.svg", svg("0 0 100 100", cdef["dark"]()))
    w(f"{base}/lockup.svg", lockup(cdef["light"](), C["ink"], C["mute"], ls=cdef["ls"]))
    w(f"{base}/lockup-dark.svg", lockup(cdef["dark"](), C["ink_d"], C["mute_d"], ls=cdef["ls"]))
    w(f"{base}/lockup-stacked.svg", lockup(cdef["light"](), C["ink"], C["mute"], stacked=True))
    w(f"{base}/appicon.svg", app_icon(cdef["icon"](), cdef["icon_bg"], scale=cdef["scale"], dy=cdef["dy"], uid=key))
    w(f"{base}/appicon-preview.svg", app_icon(cdef["icon"](), cdef["icon_bg"], scale=cdef["scale"], dy=cdef["dy"], rounded=True, uid=key + "p"))

# 색 토큰
tokens = {
    "light": {"red": C["red"], "navy": C["navy"], "ink": C["ink"], "mute": C["mute"], "line": C["line"],
              "soft": C["soft"], "bg": C["bg"], "highlight": C["hl"]},
    "dark": {"red": C["red_d"], "navy": C["navy_d"], "ink": C["ink_d"], "mute": C["mute_d"], "line": C["line_d"],
             "soft": C["soft_d"], "bg": C["bg_d"], "highlight": "#6B5D00"},
    "icon": {"deep": C["deep"], "deep2": C["deep2"]},
}
w("brand/colors.json", json.dumps(tokens, ensure_ascii=False, indent=2) + "\n")
css = ":root{\n  color-scheme: light dark;\n"
for k in tokens["light"]:
    css += f"  --{k}: light-dark({tokens['light'][k]}, {tokens['dark'][k]});\n"
css += f"  --icon-deep: {C['deep']};\n  --font: 'Noto Sans KR', system-ui, sans-serif;\n}}\n"
w("brand/tokens.css", css)

# ═════════ 2. 스토어 아이콘 (A안 기준) ═════════
icon_body = CONCEPTS["a-needle"]["icon"]()
A = CONCEPTS["a-needle"]
w("icon/src/ios-1024.svg", app_icon(icon_body, A["icon_bg"], scale=A["scale"], dy=A["dy"], uid="ios"))
w("icon/src/play-512.svg", app_icon(icon_body, A["icon_bg"], scale=A["scale"], dy=A["dy"], uid="play"))

# 안드로이드 adaptive: 108dp 캔버스(432px), 안전 영역 지름 66dp. 심볼은 안전 영역 안에.
def adaptive(body, scale=0.78):
    t = 54 - 50 * scale
    return f'<g transform="translate({t:.2f} {t:.2f}) scale({scale})">{body}</g>'
w("icon/src/android-foreground.svg", svg("0 0 108 108", adaptive(icon_body)))
w("icon/src/android-background.svg", svg("0 0 108 108",
    f'<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{C["deep"]}"/>'
    f'<stop offset="1" stop-color="{C["deep2"]}"/></linearGradient></defs><rect width="108" height="108" fill="url(#g)"/>'))
mono = sym_needle("rgba(0,0,0,0.38)", "#000", "#000", None, gap=True, uid="mono")
w("icon/src/android-monochrome.svg", svg("0 0 108 108", adaptive(mono)))

# 알림 아이콘 24dp — 흰색 단색, 투명 바탕
notif = (
    '<mask id="n" maskUnits="userSpaceOnUse" x="0" y="0" width="24" height="24"><rect width="24" height="24" fill="#fff"/>'
    '<path d="M12 16.5L14.3 7" stroke="#000" stroke-width="5" stroke-linecap="round"/><circle cx="12" cy="16.5" r="4" fill="#000"/></mask>'
    f'<path mask="url(#n)" d="{arc(12, 16.5, 8.5, -160, -20)}" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M12 16.5L14.3 7" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/><circle cx="12" cy="16.5" r="2.4" fill="#fff"/>'
)
w("icon/src/notification.svg", svg("0 0 24 24", notif))

# ═════════ 3. UI 아이콘 (24px 격자, 선 2px, 둥근 끝) ═════════
def star_pts(cx, cy, ro, ri):
    pts = []
    for i in range(10):
        r = ro if i % 2 == 0 else ri
        a = math.radians(-90 + i * 36)
        pts.append(f"{cx + r*math.cos(a):.2f} {cy + r*math.sin(a):.2f}")
    return "M" + "L".join(pts) + "Z"

STAR = star_pts(12, 12.6, 9.4, 4.3)
F = 'fill="currentColor" stroke="none"'
UI = [
    # (파일명, 한글 이름, 분류, 내용)
    ("tab-today", "오늘", "탭", '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M3.5 10h17M8 3v4M16 3v4"/>' f'<circle cx="12" cy="15.25" r="1.75" {F}/>'),
    ("tab-board", "진행판", "탭", '<path d="M5 6h11.5a3 3 0 0 1 0 6h-9a3 3 0 0 0 0 6H19"/>' f'<circle cx="5" cy="6" r="2" {F}/><circle cx="19" cy="18" r="2" {F}/>'),
    ("tab-records", "기록", "탭", '<path d="M4 4v16h16"/><path d="M8 15l3.5-4.5 3 2.5L19 7.5"/>'),
    ("tab-profile", "프로필", "탭", '<circle cx="12" cy="8" r="4"/><path d="M4.5 20c.6-3.6 3.6-5.6 7.5-5.6s6.9 2 7.5 5.6"/>'),
    ("mic", "마이크", "수업", '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11a6.5 6.5 0 0 0 13 0M12 17.5V21M9 21h6"/>'),
    ("pitch", "음높이", "수업", f'<path d="{arc(12, 17.5, 8.5, -160, -20)}"/><path d="M12 17.5L14.4 6"/><circle cx="12" cy="17.5" r="1.8" {F}/>'),
    ("ref-tone", "기준음", "수업", '<path d="M8 3v7a3 3 0 0 0 6 0V3M11 13v8"/><path d="M17.5 7a4.5 4.5 0 0 1 0 6M20 5a8 8 0 0 1 0 10"/>'),
    ("play", "재생", "수업", '<path d="M7.5 5.2v13.6a.8.8 0 0 0 1.2.7l11-6.8a.8.8 0 0 0 0-1.4l-11-6.8a.8.8 0 0 0-1.2.7z"/>'),
    ("pause", "일시정지", "수업", '<rect x="6" y="5" width="4" height="14" rx="1"/><rect x="14" y="5" width="4" height="14" rx="1"/>'),
    ("record", "녹음", "수업", f'<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5" {F}/>'),
    ("skip", "건너뛰기", "수업", '<path d="M5 5.5l10 6.5-10 6.5z"/><path d="M19 5v14"/>'),
    ("retry", "다시하기", "수업", '<path d="M4.5 12a7.5 7.5 0 1 0 2.2-5.3L4.5 9"/><path d="M4.5 4.5V9H9"/>'),
    ("headphones", "이어폰", "수업", '<path d="M4 17v-4a8 8 0 0 1 16 0v4"/><rect x="3.5" y="14" width="4" height="6.5" rx="1.5"/><rect x="16.5" y="14" width="4" height="6.5" rx="1.5"/>'),
    ("share", "공유", "동작", '<path d="M12 3.5V15M8 7.5l4-4 4 4"/><path d="M5 12.5V18a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-5.5"/>'),
    ("save", "저장", "동작", '<path d="M12 4v11M7 10.5l5 5 5-5"/><path d="M5 20h14"/>'),
    ("close", "닫기", "동작", '<path d="M6 6l12 12M18 6L6 18"/>'),
    ("back", "뒤로", "동작", '<path d="M15 5l-7 7 7 7"/>'),
    ("settings", "설정", "동작", '<path d="M4 7h8.5M17.5 7H20M4 17h2.5M11.5 17H20"/><circle cx="15" cy="7" r="2.5"/><circle cx="9" cy="17" r="2.5"/>'),
    ("bell", "알림", "동작", '<path d="M6 16.5V11a6 6 0 0 1 12 0v5.5l1.5 1.5h-15z"/><path d="M10 20.5a2 2 0 0 0 4 0"/>'),
    ("lock", "잠금", "상태", '<rect x="5" y="10.5" width="14" height="10" rx="2.5"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5M12 14.5v2"/>'),
    ("star", "별", "상태", f'<path d="{STAR}"/>'),
    ("star-fill", "별(채움)", "상태", f'<path d="{STAR}" fill="currentColor"/>'),
    ("check", "체크", "상태", '<path d="M5 12.5l4.5 4.5L19 7.5"/>'),
    ("rank", "순위", "상태", '<path d="M9 20.5V8.5h6v12M9 13H3.5v7.5M15 11.5h5.5v9M2.5 20.5h19"/><path d="M12 11.5v3.5"/>'),
    ("flag", "관문", "상태", '<path d="M5.5 21V4M5.5 4.5h12l-2.5 4 2.5 4h-12"/>'),
]
UI_ATTR = 'fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
for name, ko, cat, body in UI:
    w(f"ui-icons/{name}.svg", f'<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" {UI_ATTR}>\n{body}\n</svg>\n')
w("ui-icons/icons.json", json.dumps([{"file": f"{n}.svg", "name": ko, "group": c} for n, ko, c, _ in UI], ensure_ascii=False, indent=2) + "\n")

# ═════════ 4. 게임 에셋 ═════════
# 등급 배지 120×120. 바깥 고리 6칸 중 등급만큼 채움, 안쪽 원 색·문장으로 구분.
TIERS = [
    ("1-trainee", "연습생", "#8A92A3"),
    ("2-junior-reporter", "수습 리포터", "#5E7DC2"),
    ("3-reporter", "리포터", C["navy"]),
    ("4-caster", "캐스터", "#173A8C"),
    ("5-anchor", "앵커", C["red"]),
    ("6-main-anchor", "메인 앵커", "#A81D2E"),
]
WS = 'fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"'
def emblem(i, col):
    if i == 0:  # 새싹
        return (f'<g {WS}><path d="M60 82V60"/><path d="M60 64c0-10-7-16-17-16 0 10 7 16 17 16z" fill="#fff"/>'
                f'<path d="M60 60c0-9 6-14 15-14 0 9-6 14-15 14z" fill="#fff"/><path d="M47 82h26"/></g>')
    if i == 1:  # 수첩과 펜
        return (f'<g {WS}><rect x="42" y="40" width="24" height="40" rx="4"/><path d="M48 52h12M48 60h12M48 68h7"/></g>'
                f'<path d="M73 43h6v29l-3 6-3-6z" fill="#fff"/>')
    if i == 2:  # 손 마이크
        return (f'<circle cx="60" cy="48" r="12" fill="#fff"/><path d="M53.5 61h13l-3 23h-7z" fill="#fff"/>'
                f'<path d="M51 45h18M51 51h18" stroke="{col}" stroke-width="2.5" stroke-linecap="round"/>')
    if i == 3:  # 헤드셋
        return (f'<g {WS}><path d="M41 66v-6a19 19 0 0 1 38 0v6"/><path d="M45 76c3 7 9 9 15 9"/></g>'
                f'<rect x="36" y="60" width="10" height="17" rx="4" fill="#fff"/><rect x="74" y="60" width="10" height="17" rx="4" fill="#fff"/>'
                f'<circle cx="61" cy="85" r="4" fill="#fff"/>')
    # 5·6: 계기판 (브랜드 심볼)
    cx, cy = 60, 72
    tx, ty = P(cx, cy, 26, -80)
    b = (f'<path d="{arc(cx, cy, 22, -155, -25)}" fill="none" stroke="rgba(255,255,255,0.35)" stroke-width="7" stroke-linecap="round"/>'
         f'<path d="{arc(cx, cy, 22, -102, -78)}" fill="none" stroke="#fff" stroke-width="7"/>'
         f'<path d="M{cx} {cy}L{tx:.2f} {ty:.2f}" stroke="{C["hl"]}" stroke-width="5" stroke-linecap="round"/>'
         f'<circle cx="{cx}" cy="{cy}" r="6" fill="{C["hl"]}"/>')
    return b

for i, (fn, ko, col) in enumerate(TIERS):
    segs = ""
    for k in range(6):
        a0 = -90 + k * 60 + 5; a1 = a0 + 50
        on = k <= i
        segs += f'<path d="{arc(60, 60, 53, a0, a1)}" fill="none" stroke="{col if on else C["line"]}" stroke-width="7" stroke-linecap="round"/>'
    body = segs + f'<circle cx="60" cy="60" r="43" fill="{col}"/>'
    body += f'<circle cx="60" cy="60" r="43" fill="none" stroke="rgba(255,255,255,0.18)" stroke-width="2"/>'
    body += emblem(i, col)
    if i == 5:
        body += (f'<path d="{star_pts(60, 30, 11, 5)}" fill="{C["hl"]}" stroke="{C["ink"]}" stroke-width="2" stroke-linejoin="round"/>')
    w(f"game/badge-{fn}.svg", svg("0 0 120 120", body))

# 진행판 칸 72×72 (칸 본체 6..66). 가운데는 Day 숫자 자리로 비워 두고 상태 표시는 오른쪽 아래.
def tile(fill, stroke, sw=2, dash=None, inner=None, halo=None, mark=""):
    b = ""
    if halo:
        b += f'<rect x="1" y="1" width="70" height="70" rx="20" fill="{halo}"/>'
    d = f' stroke-dasharray="{dash}"' if dash else ""
    b += f'<rect x="6" y="6" width="60" height="60" rx="15" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>'
    if inner:
        b += f'<rect x="11" y="11" width="50" height="50" rx="10.5" fill="none" stroke="{inner}" stroke-width="1.5"/>'
    return svg("0 0 72 72", b + mark)

def corner(bg, glyph, ring="#fff"):
    return f'<circle cx="58" cy="58" r="11" fill="{bg}" stroke="{ring}" stroke-width="2.5"/><g transform="translate(50 50) scale(0.667)">{glyph}</g>'

GW = 'fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"'
g_check = f'<path d="M5 12.5l4.5 4.5L19 7.5" {GW}/>'
g_lock = f'<g {GW}><rect x="6" y="11" width="12" height="9" rx="2"/><path d="M8.5 11V8.5a3.5 3.5 0 0 1 7 0V11"/></g>'
g_flag = f'<path d="M7 20.5V4.5M7 5h10l-2 3.5 2 3.5H7" fill="none" stroke="{C["navy"]}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'

TILES = [
    ("done", "완료", tile("#E9EEFA", "#C5D3F2", mark=corner(C["navy"], g_check))),
    ("current", "현재", tile("#FFFFFF", C["red"], sw=3, halo="rgba(214,40,59,0.14)")),
    ("upcoming", "앞으로", tile("#FFFFFF", C["line"])),
    ("gate-locked", "잠긴 관문", tile(C["soft"], "#C3C8D2", inner="#C3C8D2", mark=corner("#8A92A3", g_lock))),
    ("gate-passed", "통과한 관문", tile(C["navy"], C["navy"], inner="rgba(255,255,255,0.45)", mark=corner("#fff", g_flag, ring=C["navy"]))),
]
for fn, ko, s in TILES:
    w(f"game/tile-{fn}.svg", s)

# 말 "나" 64×80 — 빨간 핀, 흰 글자 "나"는 선으로 그림(글꼴 불필요)
piece = (
    '<ellipse cx="32" cy="74" rx="13" ry="3.5" fill="rgba(0,0,0,0.18)"/>'
    f'<path d="M32 4a24 24 0 0 1 24 24c0 15-13 26-24 40C21 54 8 43 8 28A24 24 0 0 1 32 4z" fill="{C["red"]}"/>'
    '<path d="M32 4a24 24 0 0 1 24 24c0 15-13 26-24 40C21 54 8 43 8 28A24 24 0 0 1 32 4z" fill="none" stroke="#fff" stroke-width="3"/>'
    '<g fill="none" stroke="#fff" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round">'
    '<path d="M20 16.5V36.5H32"/><path d="M39 14V40M39 27H45.5"/></g>'
)
w("game/piece-me.svg", svg("0 0 64 80", piece))
piece_d = piece.replace(C["red"], C["red_d"]).replace('stroke="#fff" stroke-width="3"', f'stroke="{C["bg_d"]}" stroke-width="3"').replace('stroke="#fff" stroke-width="4.2"', f'stroke="{C["bg_d"]}" stroke-width="4.2"')
w("game/piece-me-dark.svg", svg("0 0 64 80", piece_d))

# 목록 저장 (미리보기 페이지가 씀)
manifest = dict(
    concepts={k: v["name"] for k, v in CONCEPTS.items()},
    ui=[dict(file=n, name=ko, group=c) for n, ko, c, _ in UI],
    tiers=[dict(file=f"badge-{fn}.svg", name=ko, color=col) for fn, ko, col in TIERS],
    tiles=[dict(file=f"tile-{fn}.svg", name=ko) for fn, ko, _ in TILES],
)
w("_build/manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
print("ok")
