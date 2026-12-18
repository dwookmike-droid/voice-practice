# -*- coding: utf-8 -*-
"""미리보기 페이지 2개를 만든다: brand/index.html(시안 비교), index.html(전체 에셋).
UI 아이콘은 currentColor로 색을 바꿔 볼 수 있게 페이지 안에 직접 넣는다."""
import os, json, re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
M = json.load(open(os.path.join(ROOT, "_build/manifest.json"), encoding="utf-8"))
T = json.load(open(os.path.join(ROOT, "brand/colors.json"), encoding="utf-8"))

def read(p):
    return open(os.path.join(ROOT, p), encoding="utf-8").read()

def inline(p, cls=""):
    s = read(p).strip()
    s = re.sub(r'\swidth="24" height="24"', "", s, count=1)
    return s.replace("<svg ", f'<svg class="{cls}" aria-hidden="true" ', 1)

FONT = '<link rel="preconnect" href="https://fonts.googleapis.com"><link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;500;700;900&display=swap" rel="stylesheet">'

BASE_CSS = """
:root{color-scheme:light dark;--bg:light-dark(#fff,#121317);--paper:light-dark(#fff,#1a1c21);--ink:light-dark(#15171c,#eceef2);
--mute:light-dark(#5d6270,#9aa0ad);--line:light-dark(#e3e4e8,#2c2f37);--soft:light-dark(#f3f4f6,#1f2228);
--red:light-dark(#d6283b,#ff6b78);--navy:light-dark(#2457c5,#7ea6ff)}
:root[data-theme=light]{color-scheme:light}:root[data-theme=dark]{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.6 'Noto Sans KR',system-ui,sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:1180px;margin:0 auto;padding:40px 28px 80px}
h1{font-size:28px;font-weight:900;margin:0 0 6px;letter-spacing:-.02em}
h2{font-size:20px;font-weight:900;margin:56px 0 4px;letter-spacing:-.01em}
h3{font-size:15px;font-weight:700;margin:0 0 10px}
p.lead,.note{color:var(--mute);margin:0 0 18px}
.note{font-size:13px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:22px}
.row{display:flex;gap:18px;flex-wrap:wrap;align-items:flex-end}
.cap{font-size:12px;color:var(--mute);margin-top:6px;text-align:center}
code{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;color:var(--mute)}
.top{display:flex;justify-content:space-between;align-items:flex-start;gap:20px;flex-wrap:wrap}
.seg{display:inline-flex;border:1px solid var(--line);border-radius:999px;padding:3px;background:var(--soft)}
.seg button{font:inherit;font-size:13px;border:0;background:none;color:var(--mute);padding:6px 14px;border-radius:999px;cursor:pointer}
.seg button[aria-pressed=true]{background:var(--paper);color:var(--ink);font-weight:700;box-shadow:0 1px 2px rgba(0,0,0,.12)}
.tag{display:inline-block;font-size:12px;font-weight:700;color:#fff;background:var(--red);border-radius:999px;padding:2px 10px;margin-left:8px;vertical-align:3px}
"""

THEME_JS = """
<script>
document.querySelectorAll('[data-set-theme]').forEach(b=>b.addEventListener('click',()=>{
  document.documentElement.dataset.theme=b.dataset.setTheme;
  document.querySelectorAll('[data-set-theme]').forEach(x=>x.setAttribute('aria-pressed',x===b));
}));
</script>"""

THEME_SEG = ('<div class="seg" role="group" aria-label="화면 모드">'
             '<button data-set-theme="light" aria-pressed="true">밝게</button>'
             '<button data-set-theme="dark" aria-pressed="false">어둡게</button></div>')

# ───────── brand/index.html ─────────
INFO = {
    "a-needle": dict(
        idea="수업 화면의 음높이 바늘이 남색 목표 구간 안에 들어와 있는 순간. 앱에서 하는 일을 그대로 그렸습니다.",
        pros=["앱의 핵심 동작(바늘을 목표 구간에 넣기)이 곧 로고", "지금 맥 Dock 아이콘과 이어져 바꿔도 낯설지 않음", "마이크 아이콘이 많은 음성 앱 사이에서 구별됨", "29px까지 줄여도 형태가 읽힘"],
        cons=["처음 보면 측정기·속도계로 읽힐 수 있음 (앱 이름이 보완)"],
    ),
    "b-onair": dict(
        idea="방송용 마이크 몸통 안에 음파 막대, 오른쪽 위에 방송 중 표시등.",
        pros=["'말하기·방송'이 가장 빨리 전달됨", "단순해서 어디에 놓아도 깔끔함"],
        cons=["녹음기·노래방·보이스 메모 앱과 비슷해 스토어 검색 결과에서 묻힘", "훈련·성장 요소가 드러나지 않음"],
    ),
    "c-curve": dict(
        idea="말풍선 안에서 흔들리던 음높이 곡선이 목표 띠 안으로 들어와 멈추고, 끝에 빨간 점(나).",
        pros=["말하기와 음높이 교정을 함께 표현", "흰 바탕이라 밝은 홈 화면에서 깔끔함"],
        cons=["작은 크기에서 곡선과 띠가 흐려짐", "말풍선 모양이 메신저 앱처럼 보일 수 있음"],
    ),
}
ORDER = ["a-needle", "b-onair", "c-curve"]

def concept_block(k):
    i = INFO[k]; nm = M["concepts"][k]; rec = '<span class="tag">추천</span>' if k == "a-needle" else ""
    b = f'<section class="card concept"><h2 style="margin-top:0">{nm}{rec}</h2><p class="lead">{i["idea"]}</p>'
    b += '<div class="grid2">'
    b += f'<div><h3>앱 아이콘</h3><div class="row">'
    b += f'<div><img src="{k}/appicon-preview.svg" width="152" height="152" alt=""><div class="cap">152</div></div>'
    for s in (60, 40, 29):
        b += f'<div><img src="{k}/appicon-preview.svg" width="{s}" height="{s}" alt=""><div class="cap">{s}</div></div>'
    b += '</div><div class="home row" style="margin-top:14px">'
    for kk in ORDER:
        b += f'<div><img src="{kk}/appicon-preview.svg" width="58" height="58" alt="" class="{"me" if kk==k else ""}" style="{"outline:2px solid #ff6b78;outline-offset:4px;border-radius:14px" if kk==k else ""}"></div>'
    b += '</div><div class="cap" style="text-align:left">어두운 홈 화면에서 세 안을 나란히</div></div>'
    b += f'<div><h3>심볼</h3><div class="row">'
    b += f'<div class="sw light"><img src="{k}/symbol.svg" width="104" height="104" alt=""></div>'
    b += f'<div class="sw dark"><img src="{k}/symbol-dark.svg" width="104" height="104" alt=""></div></div></div>'
    b += '</div>'
    b += f'<h3 style="margin-top:22px">워드마크 (가로·세로)</h3><div class="row">'
    b += f'<div class="sw light pad"><img src="{k}/lockup.svg" height="64" alt="아나운서처럼 말하기"></div>'
    b += f'<div class="sw dark pad"><img src="{k}/lockup-dark.svg" height="64" alt=""></div>'
    b += f'<div class="sw light pad"><img src="{k}/lockup-stacked.svg" height="110" alt=""></div></div>'
    b += '<div class="grid2 pc" style="margin-top:20px"><div><h3>좋은 점</h3><ul>' + "".join(f"<li>{x}</li>" for x in i["pros"]) + '</ul></div>'
    b += '<div><h3>걸리는 점</h3><ul>' + "".join(f"<li>{x}</li>" for x in i["cons"]) + '</ul></div></div></section>'
    return b

def swatches():
    b = '<div class="grid2">'
    for mode, lab in (("light", "밝은 모드"), ("dark", "어두운 모드")):
        bg = T[mode]["bg"]; ink = T[mode]["ink"]
        b += f'<div class="pal" style="background:{bg};color:{ink};border:1px solid {T[mode]["line"]}"><h3>{lab}</h3><div class="row">'
        for key, ko in (("red", "빨강 · 주 동작, 내 위치"), ("navy", "남색 · 목표 구간, 통과"), ("ink", "글자"), ("mute", "보조 글자"), ("line", "선"), ("soft", "옅은 면"), ("highlight", "강조(최상위 등급)")):
            v = T[mode][key]
            b += f'<div class="chip"><span style="background:{v}"></span><b>{ko}</b><code>{v}</code></div>'
        b += '</div></div>'
    b += '</div>'
    return b

BRAND_CSS = BASE_CSS + """
.concept{margin-top:26px}
.grid2{display:grid;grid-template-columns:1fr 1fr;gap:26px}
@media(max-width:820px){.grid2{grid-template-columns:1fr}}
.sw{border-radius:14px;display:flex;align-items:center;justify-content:center;padding:14px;border:1px solid var(--line)}
.sw.light{background:#fff}.sw.dark{background:#121317;border-color:#2c2f37}.sw.pad{padding:22px 26px}
.home{background:linear-gradient(160deg,#2b2f3a,#0f1116);padding:16px;border-radius:16px;gap:16px}
.home img.dim{opacity:.55}
.pc ul{margin:0;padding-left:18px}.pc li{margin:2px 0}
.pal{border-radius:16px;padding:18px}
.chip{display:flex;flex-direction:column;gap:2px;width:120px;font-size:12px}
.chip span{display:block;height:44px;border-radius:10px;border:1px solid rgba(127,127,127,.25)}
.chip b{font-weight:500}.chip code{color:inherit;opacity:.7}
.verdict{border-left:4px solid var(--red);padding:4px 0 4px 16px;margin:18px 0 0}
"""

brand = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>브랜드 시안 비교 — 아나운서처럼 말하기</title>{FONT}<style>{BRAND_CSS}</style></head><body><div class="wrap">
<div class="top"><div><h1>브랜드 시안 비교</h1><p class="lead">앱 이름(가칭) 「아나운서처럼 말하기」 · 글꼴 Noto Sans KR · 2026-12-18</p></div>{THEME_SEG}</div>
<div class="verdict"><b>추천: A안 · 바늘.</b> 앱에서 매일 보는 바늘과 남색 목표 구간이 그대로 아이콘이 되고, 지금 Dock 아이콘과도 이어집니다. 스토어 아이콘·안드로이드 아이콘은 A안 기준으로 만들어 두었습니다. 다른 안으로 바꾸면 <code>_build/gen.py</code>에서 기준 안만 바꿔 다시 만들면 됩니다.</div>
{''.join(concept_block(k) for k in ORDER)}
<h2>색 체계</h2><p class="lead">앱(voice-practice-app.html)의 --red, --blue 값과 같습니다. 빨강은 내가 누를 것·내 위치, 남색은 도달할 목표와 통과에만 씁니다.</p>
{swatches()}
<p class="note" style="margin-top:14px">아이콘 바탕용 짙은 남색 <code>{T['icon']['deep']}</code> → <code>{T['icon']['deep2']}</code>. 값은 <code>brand/colors.json</code>, <code>brand/tokens.css</code>.</p>
</div>{THEME_JS}</body></html>"""
open(os.path.join(ROOT, "brand/index.html"), "w", encoding="utf-8").write(brand)

# ───────── index.html (전체 에셋) ─────────
IDX_CSS = BASE_CSS + """
nav.toc{display:flex;gap:6px;flex-wrap:wrap;margin:16px 0 0}
nav.toc a{font-size:13px;color:var(--ink);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:4px 12px}
.concepts{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}
.concepts .card{text-align:center}.concepts img{border-radius:0}
.store{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:16px}
.store .card{display:flex;flex-direction:column;align-items:center;gap:6px}
.store .ttl{font-weight:700;font-size:14px}
.ad{position:relative;width:132px;height:132px}
.ad img{position:absolute;inset:0;width:100%;height:100%}
.ad.circle{clip-path:circle(50%)}.ad.squircle{clip-path:inset(0 round 34%)}.ad.tear{clip-path:inset(0 round 50% 50% 50% 14%)}
.ad .safe{position:absolute;left:19.4%;top:19.4%;width:61.2%;height:61.2%;border:1.5px dashed #ff6b78;border-radius:50%;display:none}
.showsafe .ad .safe{display:block}
.themed{width:110px;height:110px;overflow:hidden;border-radius:50%;background:#d8e2ff;display:flex;align-items:center;justify-content:center}

.statusbar{background:#1b1d22;border-radius:12px;padding:10px 14px;display:flex;align-items:center;gap:10px;color:#fff;font-size:12px}
.icons{display:grid;grid-template-columns:repeat(auto-fill,minmax(128px,1fr));gap:10px}
.ic{border:1px solid var(--line);border-radius:14px;padding:14px 8px 10px;text-align:center;background:var(--paper)}
.ic .big{width:48px;height:48px;display:block;margin:0 auto 6px}
.ic .sm{width:24px;height:24px}
.ic .n{font-size:13px;font-weight:700}.ic code{font-size:11px}
.ic .tone{display:flex;justify-content:center;gap:8px;margin:6px 0 4px}
.gridov .big{background-image:linear-gradient(rgba(214,40,59,.18) 1px,transparent 1px),linear-gradient(90deg,rgba(214,40,59,.18) 1px,transparent 1px);background-size:2px 2px;outline:1px solid rgba(214,40,59,.4)}
.grp{font-size:12px;color:var(--mute);font-weight:700;margin:18px 0 8px}
.badges{display:grid;grid-template-columns:repeat(6,1fr);gap:12px}
@media(max-width:820px){.badges{grid-template-columns:repeat(3,1fr)}.concepts{grid-template-columns:1fr}}
.badges .card{text-align:center;padding:16px 8px}.badges img{width:100%;max-width:110px}
.badges .lv{font-size:12px;color:var(--mute)}.badges .n{font-weight:900}
.tiles{display:flex;gap:18px;flex-wrap:wrap}
.tile{position:relative;width:72px;height:72px}
.tile img{width:72px;height:72px;display:block}
.tile .d{position:absolute;inset:6px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:19px;color:#15171c}
.tile.white .d{color:#fff}.tile.mute .d{color:#8a92a3}
.tile .pc{position:absolute;left:50%;bottom:52px;width:36px;margin-left:-18px;pointer-events:none;z-index:2}
.board{background:#fff;color:#15171c;border-radius:18px;padding:22px 22px 16px;border:1px solid var(--line)}
.board .wk{display:flex;gap:10px;align-items:flex-end;margin-bottom:16px}
.board .wl{width:56px;font-size:12px;color:#5d6270;font-weight:700;align-self:center}
.board .tile{width:64px;height:64px}.board .tile img{width:64px;height:64px}.board .tile .d{inset:5px;font-size:17px}
.board .tile .stars{position:absolute;left:0;right:0;bottom:-15px;text-align:center;font-size:10px;letter-spacing:1px;color:#2457c5}
.legend{display:flex;gap:16px;flex-wrap:wrap;margin-top:10px;font-size:12px;color:#5d6270}
.pieces{display:flex;gap:20px;align-items:flex-end}
.files{columns:2;font-size:13px}.files code{color:var(--ink)}
"""

def store_section():
    b = '<div class="store">'
    b += ('<div class="card"><div class="ttl">iOS App Store</div><img src="icon/ios/AppIcon-1024.png" width="160" height="160" style="border-radius:36px" alt="">'
          '<div class="cap">1024×1024 PNG · 알파 없음 · 모서리는 iOS가 깎음<br><code>icon/ios/AppIcon-1024.png</code></div></div>')
    b += ('<div class="card"><div class="ttl">Google Play</div><img src="icon/play/play-store-512.png" width="160" height="160" style="border-radius:32px" alt="">'
          '<div class="cap">512×512 PNG · 모서리는 Play가 깎음<br><code>icon/play/play-store-512.png</code></div></div>')
    b += '<div class="card" id="adcard"><div class="ttl">Android adaptive (기기별 모양)</div><div class="row" style="gap:10px;justify-content:center">'
    for cls in ("circle", "squircle", "tear"):
        b += (f'<div class="ad {cls}" style="width:84px;height:84px"><img src="icon/android/ic_launcher_background.png" alt=""><img src="icon/android/ic_launcher_foreground.png" alt=""><span class="safe"></span></div>')
    b += ('</div><label class="cap"><input type="checkbox" id="safe"> 안전 영역(66dp) 보기</label>'
          '<div class="cap">전경·배경 각 432×432 (108dp, xxxhdpi)<br><code>icon/android/ic_launcher_*.png</code></div></div>')
    b += ('<div class="card"><div class="ttl">Android 테마(단색) 아이콘</div>'
          '<div class="row" style="gap:12px;justify-content:center">' + "".join(f'<div class="themed" style="background:{bg}">' + read("icon/src/android-monochrome.svg").replace('#000"', fg + '"').replace("rgba(0,0,0,0.38)", fg + '" stroke-opacity="0.38').replace("<svg ", '<svg width="110" height="110" ', 1).replace('id="m-mono"', 'id="m-mono' + fg[1:] + '"').replace('url(#m-mono)', 'url(#m-mono' + fg[1:] + ')') + '</div>' for bg, fg in (("#d8e2ff", "#24336b"), ("#3a2f2a", "#ffd9c7"))) + '</div>'
          '<div class="cap">시스템이 배경색에 맞춰 칠함 · 바늘 둘레는 비워서 겹쳐도 구분됨<br><code>icon/android/ic_launcher_monochrome.png</code></div></div>')
    b += ('<div class="card"><div class="ttl">알림 아이콘 (24dp 단색)</div>'
          '<div class="statusbar"><img src="icon/android/notification/drawable-xxxhdpi/ic_stat_notify.png" width="24" height="24" alt=""> 오늘 수업 · Day 5 할 시간입니다</div>'
          '<div class="row" style="justify-content:center;margin-top:8px;background:#1b1d22;border-radius:12px;padding:12px 18px">'
          '<img src="icon/src/notification.svg" width="24" height="24" alt=""><img src="icon/src/notification.svg" width="48" height="48" alt=""><img src="icon/src/notification.svg" width="96" height="96" alt=""></div>'
          '<div class="cap">흰색 + 투명 · mdpi~xxxhdpi 5종<br><code>icon/android/notification/</code></div></div>')
    b += '</div>'
    return b

def ui_section():
    b = ""
    groups = []
    for it in M["ui"]:
        if it["group"] not in groups: groups.append(it["group"])
    for g in groups:
        b += f'<div class="grp">{g}</div><div class="icons">'
        for it in [x for x in M["ui"] if x["group"] == g]:
            p = f'ui-icons/{it["file"]}.svg'
            ic = inline(p, "big")
            sm = inline(p, "sm")
            b += (f'<div class="ic">{ic}<div class="tone"><span style="color:var(--ink)">{sm}</span><span style="color:var(--red)">{sm}</span><span style="color:var(--navy)">{sm}</span></div>'
                  f'<div class="n">{it["name"]}</div><code>{it["file"]}.svg</code></div>')
        b += '</div>'
    return b

def game_section():
    b = '<h3>등급 배지 6단계</h3><div class="badges">'
    for i, t in enumerate(M["tiers"]):
        b += f'<div class="card"><img src="game/{t["file"]}" alt=""><div class="lv">{i+1}단계</div><div class="n">{t["name"]}</div></div>'
    b += '</div><p class="note" style="margin-top:10px">바깥 고리 6칸 중 채워진 칸 수 = 단계. 연습생 새싹 → 수습 리포터 수첩 → 리포터 손마이크 → 캐스터 헤드셋 → 앵커 바늘 → 메인 앵커 바늘과 노란 별.</p>'
    b += '<h3 style="margin-top:30px">진행판 칸 상태 5종</h3><div class="card" style="background:#fff;color:#15171c"><div class="tiles">'
    looks = {"done": ("", "5"), "current": ("", "6"), "upcoming": ("", "8"), "gate-locked": ("mute", "14"), "gate-passed": ("white", "7")}
    for t in M["tiles"]:
        k = t["file"][5:-4]; cls, d = looks[k]
        b += (f'<div style="text-align:center"><div class="tile {cls}"><img src="game/{t["file"]}" alt=""><span class="d">{d}</span></div>'
              f'<div class="cap" style="color:#5d6270">{t["name"]}<br><code>{t["file"]}</code></div></div>')
    b += '</div><p class="note" style="color:#5d6270;margin:14px 0 0">가운데는 Day 숫자 자리로 비워 두었습니다(앱에서 글자로 얹음). 상태 표시는 오른쪽 아래. 관문 칸은 안쪽 겹테두리로 구분합니다.</p></div>'
    # 보드 예시
    b += '<h3 style="margin-top:30px">진행판 예시 (1~2주차, 지금 Day 10)</h3><div class="board">'
    def cell(day, state):
        cls = {"gate-locked": "mute", "gate-passed": "white"}.get(state, "")
        stars = {"done": "★★★" if day % 3 else "★★☆", "gate-passed": "★★★"}.get(state, "")
        st = f'<span class="stars">{stars}</span>' if stars else ""
        pc = '<img class="pc" src="game/piece-me.svg" alt="나">' if state == "current" else ""
        return f'<div class="tile {cls}"><img src="game/tile-{state}.svg" alt=""><span class="d">{day}</span>{st}{pc}</div>'
    w1 = [(d, "done") for d in range(1, 7)] + [(7, "gate-passed")]
    w2 = [(8, "done"), (9, "done"), (10, "current"), (11, "upcoming"), (12, "upcoming"), (13, "upcoming"), (14, "gate-locked")]
    b += '<div class="wk" style="margin-top:34px"><span class="wl">1주차</span>' + "".join(cell(*c) for c in w1) + '</div>'
    b += '<div class="wk" style="margin-top:44px"><span class="wl">2주차</span>' + "".join(cell(*c) for c in w2) + '</div>'
    b += '<div class="legend"><span>남색 = 끝낸 칸·통과한 관문</span><span>빨강 = 지금 위치(말 「나」)</span><span>회색 겹테두리 = 아직 잠긴 관문</span></div></div>'
    b += ('<h3 style="margin-top:30px">말 「나」</h3><div class="row"><div class="card pieces" style="background:#fff">'
          '<img src="game/piece-me.svg" width="64" height="80" alt=""><img src="game/piece-me.svg" width="40" height="50" alt=""><img src="game/piece-me.svg" width="26" height="32" alt=""></div>'
          '<div class="card pieces" style="background:#121317;border-color:#2c2f37"><img src="game/piece-me-dark.svg" width="64" height="80" alt=""><img src="game/piece-me-dark.svg" width="40" height="50" alt=""></div></div>'
          '<p class="note" style="margin-top:8px">「나」 글자는 선으로 그려 글꼴 없이도 같은 모양입니다. <code>game/piece-me.svg</code>, <code>game/piece-me-dark.svg</code></p>')
    return b

concepts = '<div class="concepts">'
for k in ORDER:
    rec = '<span class="tag">추천</span>' if k == "a-needle" else ""
    concepts += (f'<a class="card" href="brand/index.html" style="color:inherit;text-decoration:none"><img src="brand/{k}/appicon-preview.svg" width="120" height="120" alt="">'
                 f'<div style="font-weight:700;margin-top:8px">{M["concepts"][k]}{rec}</div></a>')
concepts += '</div>'

index = f"""<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>에셋 미리보기 — 아나운서처럼 말하기</title>{FONT}<style>{IDX_CSS}</style></head><body><div class="wrap">
<div class="top"><div><h1>에셋 미리보기</h1><p class="lead">아나운서처럼 말하기(가칭) · 브랜드·아이콘·게임 에셋 · 모두 SVG 원본, 생성 스크립트 <code>_build/gen.py</code></p></div>{THEME_SEG}</div>
<nav class="toc"><a href="#brand">브랜드 시안</a><a href="#store">스토어 아이콘</a><a href="#ui">UI 아이콘</a><a href="#game">게임</a><a href="#files">파일</a></nav>

<h2 id="brand">1. 브랜드 시안</h2><p class="lead">세 안 비교는 <a href="brand/index.html">brand/index.html</a>. 아래 아이콘들은 추천안(A · 바늘) 기준입니다.</p>
{concepts}

<h2 id="store">2. 스토어 아이콘 (A안)</h2><p class="lead">제출용 PNG는 <code>icon/</code>, 원본 SVG는 <code>icon/src/</code>.</p>
{store_section()}

<h2 id="ui">3. UI 아이콘 {len(M['ui'])}개</h2><p class="lead">24px 격자 · 선 2px · 끝과 모서리 둥글게 · 색은 <code>currentColor</code>라 글자색을 따라갑니다. 큰 그림은 48px(2배), 작은 셋은 24px 실제 크기.</p>
<label class="note"><input type="checkbox" id="gridov"> 2px 격자 겹쳐 보기</label>
<div id="uiwrap">{ui_section()}</div>

<h2 id="game">4. 게임 에셋</h2><p class="lead">등급 배지, 진행판 칸, 말 「나」.</p>
{game_section()}

<h2 id="files">5. 파일</h2>
<div class="card files">
<div><code>brand/index.html</code> 시안 비교</div>
<div><code>brand/a-needle/ · b-onair/ · c-curve/</code> 심볼(밝게·어둡게), 가로·세로 워드마크, 앱 아이콘</div>
<div><code>brand/colors.json · tokens.css</code> 색 값</div>
<div><code>icon/ios/AppIcon-1024.png</code></div>
<div><code>icon/play/play-store-512.png</code></div>
<div><code>icon/android/ic_launcher_foreground|background|monochrome.png</code></div>
<div><code>icon/android/mipmap-anydpi-v26/ic_launcher.xml</code></div>
<div><code>icon/android/notification/drawable-*/ic_stat_notify.png</code></div>
<div><code>icon/src/*.svg</code> 아이콘 원본</div>
<div><code>ui-icons/*.svg</code>, <code>ui-icons/icons.json</code></div>
<div><code>game/badge-*.svg</code>, <code>game/tile-*.svg</code>, <code>game/piece-me*.svg</code></div>
<div><code>_build/gen.py</code> SVG 생성 · <code>_build/build_pages.py</code> 이 페이지 · <code>_build/render.sh</code> PNG 변환</div>
</div>
</div>{THEME_JS}
<script>
document.getElementById('safe').addEventListener('change',e=>document.getElementById('adcard').classList.toggle('showsafe',e.target.checked));
document.getElementById('gridov').addEventListener('change',e=>document.getElementById('uiwrap').classList.toggle('gridov',e.target.checked));
</script></body></html>"""
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(index)
print("pages ok")
