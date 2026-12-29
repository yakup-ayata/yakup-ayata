#!/usr/bin/env python3
"""Profil README kartlarını çizer. Yalnızca standart kütüphane kullanır.

  python scripts/render_readme_cards.py            data/contributions.json ile çizer
  python scripts/render_readme_cards.py --fetch    önce GitHub'dan veriyi çeker
  STATIC=1 python scripts/render_readme_cards.py   son kareyi cards-static/ içine çizer (ekran görüntüsü için)

--fetch için GH_LOGIN ve GITHUB_TOKEN ortam değişkenleri gerekir (Action bunları verir).
"""
import base64
import json
import math
import os
import re
import sys
import urllib.request
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "contributions.json"
STATIC = os.environ.get("STATIC") == "1"
CARDS = ROOT / ("cards-static" if STATIC else "cards")

# ---- Metinler: burayı değiştir, sonra betiği çalıştır ----
NAME = "Yakup"
TAGLINE = ["Gömülü yazılım ve yapay zekâ geliştiriyorum.", "Roket uçuş yazılımı, Türkçe metin analizi, siber güvenlik."]
SCHOOL = "İstanbul Medipol Üniversitesi, Yönetim Bilişim Sistemleri"
TILES = [
    ("veri", "Veri", "#1f4bff", "#ffffff", [("Similix", ["Metinlerin anlam", "yakınlığını ölçer"]), ("JARVIS", ["Yapay zekâ asistanı"])]),
    ("roket", "Roket", "#ff6a2b", "#11152a", [("GÖKMEN", ["TEKNOFEST 2026 Orta", "İrtifa finalisti"]), ("Gömülü yazılım", ["STM32, yer istasyonu"])]),
    ("guvenlik", "Güvenlik", "#ffc91f", "#11152a", [("Attack Mutation", ["95 teknikle saldırı", "tespitini sınar"]), ("Sanal laboratuvar", ["Yalıtılmış iki makine"])]),
]
# dosya adı, başlık, açıklama satırları, kullanılanlar, renk, herkese açık mı
# (bir depoyu açınca False'u True yap ve README.md'deki kartını <a href="..."> içine al)
REPOS = [
    ("repo-istasyon", "Yer İstasyonu", ["STM32 roket uçuş kontrol yazılımı ve", "uçuşu izleyen yer istasyonu"], "C++ · STM32 · TypeScript", "#ff6a2b", False),
    ("repo-attack-mutation", "Attack Mutation", ["95 gerçek tekniği çeşitlendirip saldırı", "tespit sistemlerini sınar"], "Python · MITRE ATT&amp;CK", "#ffc91f", False),
    ("repo-jarvis", "JARVIS", ["Sohbet eden, web'de araştıran ve", "macOS'u yöneten yapay zekâ asistanı"], "Python · TypeScript · React", "#1f4bff", True),
    ("repo-safe-route", "Safe Route Istanbul", ["Deprem riskine göre en güvenli rotayı", "normal rotayla karşılaştırır"], "FastAPI · React · Leaflet", "#7d9bff", True),
]
# -----------------------------------------------------------

MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
LIGHT = {"ink": "#11152a", "mute": "#4a5064", "bar": "#cfd4e0", "best": "#1f4bff", "besttext": "#1a3fd6",
         "levels": ["#e8ebf3", "#b9c8ff", "#7d9bff", "#1f4bff", "#0c2590"], "shine": "#7d9bff"}
DARK = {"ink": "#f0f3ff", "mute": "#a9b1c9", "bar": "#3a4259", "best": "#5b7fff", "besttext": "#9db3ff",
        "levels": ["#1d2333", "#1e348f", "#2f55e6", "#6d8dff", "#c3d0ff"], "shine": "#7d9bff"}


def fetch():
    """Son 12 takvim ayının katkılarını alır (bu ay dahil)."""
    login, token = os.environ["GH_LOGIN"], os.environ["GITHUB_TOKEN"]
    now = datetime.now(timezone.utc)
    y, m = (now.year, 1) if now.month == 12 else (now.year - 1, now.month + 1)
    query = """query($l:String!,$f:DateTime!,$t:DateTime!){user(login:$l){contributionsCollection(from:$f,to:$t){
      contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""
    variables = {"l": login, "f": f"{y}-{m:02d}-01T00:00:00Z", "t": now.strftime("%Y-%m-%dT%H:%M:%SZ")}
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": variables}).encode(),
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json", "User-Agent": login})
    with urllib.request.urlopen(req, timeout=30) as r:
        out = json.load(r)
    if out.get("errors") or not (out.get("data") or {}).get("user"):
        sys.exit(f"GitHub veriyi vermedi: {out.get('errors') or 'kullanıcı bulunamadı'}")
    weeks = out["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = {d["date"]: d["contributionCount"] for w in weeks for d in w["contributionDays"]
            if d["date"] >= f"{y}-{m:02d}-01"}
    DATA.write_text(json.dumps({"sample": False, "days": days}, indent=0) + "\n", encoding="utf-8")


def font(name, family, weight):
    b64 = base64.b64encode((ROOT / "fonts" / f"{name}.woff").read_bytes()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff;base64,{b64}) format('woff')}}"


FONTS = {"display": font("display", "D", 800), "bold": font("bold", "T", 700), "text": font("text", "T", 500)}
BASE = """text{font-family:T,Arial,sans-serif;font-weight:500}.d{font-family:D,Arial,sans-serif;font-weight:800}.b{font-weight:700}
.still{display:none}
@keyframes rise{from{opacity:0;transform:translateY(26px)}}
@keyframes pop{from{opacity:0;transform:scale(.2)}}
@keyframes grow{from{transform:scaleY(0)}}
.rise{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}
.pop{transform-box:fill-box;transform-origin:center;animation:pop .35s ease-out both}
"""
FINAL = "*{animation:none!important}.anim{display:none}.still{display:inline}"
REDUCED = FINAL if STATIC else f"@media (prefers-reduced-motion:reduce){{{FINAL}}}"


def svg(name, w, h, body, title, css="", fonts=("display", "bold", "text")):
    style = "".join(FONTS[f] for f in fonts) + BASE + css + REDUCED
    (CARDS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" lang="tr">'
        f"<title>{title}</title><style>{style}</style>{body}</svg>\n", encoding="utf-8")


def hero(c, suffix):
    photo = next((p for p in (ROOT / "assets").glob("foto.*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")), None)
    x, face = 0, ""
    if photo:
        mime = "png" if photo.suffix.lower() == ".png" else "jpeg"
        b64 = base64.b64encode(photo.read_bytes()).decode()
        face = (f'<svg class="rise" width="200" height="248" y="14"><image width="200" height="248" '
                f'preserveAspectRatio="xMidYMid slice" href="data:image/{mime};base64,{b64}"/></svg>')
        x = 232
    size = 104 if photo else 128
    name = f'<text class="d" x="{x - 4}" y="98" font-size="{size}"'
    body = f"""<defs><linearGradient id="s" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="160" y2="40">
<stop offset="0" stop-color="{c['shine']}" stop-opacity="0"/><stop offset=".5" stop-color="{c['shine']}"/><stop offset="1" stop-color="{c['shine']}" stop-opacity="0"/>
<animateTransform attributeName="gradientTransform" type="translate" values="-300 0;800 0;800 0" keyTimes="0;.3;1" dur="6s" begin="1s" repeatCount="indefinite"/></linearGradient></defs>
{face}<g class="rise">{name} fill="{c['ink']}">{NAME}</text><g class="anim">{name} fill="url(#s)">{NAME}</text></g></g>"""
    for i, line in enumerate(TAGLINE):
        body += f'<text class="rise" style="animation-delay:{.15 + i * .12:.2f}s" x="{x}" y="{168 + i * 36}" font-size="{(26 if photo else 30) if i == 0 else 22}" fill="{c["ink"]}">{line}</text>'
    body += f'<text class="rise" style="animation-delay:.55s" x="{x}" y="262" font-size="17" fill="{c["mute"]}">{SCHOOL}</text>'
    svg("hero" + suffix, 846, 274, body, f"{NAME}. {' '.join(TAGLINE)}")


def longest_streak(days):
    best = run = 0
    for n in days.values():
        run = run + 1 if n else 0
        best = max(best, run)
    return best


def graph(c, suffix, days, sample):
    first = date.fromisoformat(min(days))
    start = first - timedelta(days=(first.weekday() + 1) % 7)  # haftalar pazar başlar
    top = max(days.values())
    cols = (date.fromisoformat(max(days)) - start).days // 7 + 1
    step = 846 / cols
    cells = ""
    for iso, n in days.items():
        col, row = divmod((date.fromisoformat(iso) - start).days, 7)
        level = 0 if not n else min(4, 1 + int(3.999 * math.log(n) / math.log(max(top, 2))))
        cells += (f'<rect class="pop" style="animation-delay:{3.4 + col * .022:.2f}s" x="{col * step:.1f}" y="{66 + row * step:.1f}" '
                  f'width="{step - 3:.1f}" height="{step - 3:.1f}" rx="2" fill="{c["levels"][level]}"/>')
    total, frames, t = sum(days.values()), "", 3.4
    head = f'<text class="d" x="0" y="40" font-size="44" fill="{c["ink"]}"'
    values = sorted({round(total * (1 - (1 - i / 17) ** 3)) for i in range(18)})
    for i, v in enumerate(values):
        dur = "indefinite" if i == len(values) - 1 else f"{.045 + i * .004:.3f}s"
        frames += f'{head} visibility="hidden">{v}<set attributeName="visibility" to="visible" begin="{t:.3f}s" dur="{dur}"/></text>'
        t += .045 + i * .004
    note = "Örnek veri" if sample else "Son 12 ay"
    label_x = len(str(total)) * 31 + 12
    still = head.replace('class="d"', 'class="d still"')
    body = (f'<g class="anim">{frames}</g>{still}>{total}</text>'
            f'<text class="b" x="{label_x}" y="40" font-size="22" fill="{c["ink"]}">katkı</text>'
            f'<text x="846" y="40" text-anchor="end" font-size="17" fill="{c["mute"]}">{note}</text>{cells}')
    svg("graph" + suffix, 846, round(66 + 7 * step + 4), body, f"{note}: {total} katkı")


def months(c, suffix, days, sample):
    sums = {}
    for iso, n in days.items():
        sums[iso[:7]] = sums.get(iso[:7], 0) + n
    items = sorted(sums.items())[-12:]
    top = max(n for _, n in items)
    slot, body, done = 846 / len(items), "", False
    for i, (key, n) in enumerate(items):
        best = n == top and top > 0 and not done
        done = done or best
        h = 2 if not top else max(2, n / top * 130)
        x, mid, d = i * slot, i * slot + (slot - 8) / 2, 1.9 + i * .07
        body += (f'<rect style="transform-box:fill-box;transform-origin:bottom;animation:grow .8s cubic-bezier(.2,.8,.2,1) {d:.2f}s both" '
                 f'x="{x:.1f}" y="{162 - h:.1f}" width="{slot - 8:.1f}" height="{h:.1f}" fill="{c["best" if best else "bar"]}"/>'
                 f'<text x="{mid:.1f}" y="184" text-anchor="middle" font-size="17" fill="{c["mute"]}">{MONTHS[int(key[5:]) - 1]}</text>')
        if best:
            body += f'<text class="d pop" style="animation-delay:3.2s" x="{mid:.1f}" y="{152 - h:.1f}" text-anchor="middle" font-size="24" fill="{c["besttext"]}">{n}</text>'
    active = sum(1 for n in days.values() if n)
    busy = date.fromisoformat(max(days, key=days.get))
    stats = [(f"{longest_streak(days)} gün", "en uzun seri"), (f"{active} gün", "aktif"),
             (f"{busy.day} {MONTHS[busy.month - 1]}" if max(days.values()) else "Yok", "en yoğun gün")]
    for i, (value, label) in enumerate(stats):
        body += (f'<g class="rise" style="animation-delay:{2.3 + i * .12:.2f}s"><text class="d" x="{i * 282}" y="238" font-size="34" fill="{c["ink"]}">{value}</text>'
                 f'<text x="{i * 282}" y="264" font-size="17" fill="{c["mute"]}">{label}</text></g>')
    body = f'<text x="0" y="18" font-size="20" class="b" fill="{c["ink"]}">{"Örnek veri" if sample else "Aylık katkılar"}</text><g transform="translate(0 38)">{body}</g>'
    svg("months" + suffix, 846, 312, body, "Aylık katkılar: " + ", ".join(f"{MONTHS[int(k[5:]) - 1]} {n}" for k, n in items))


def tile(i, name, title, bg, ink, items):
    css = """@keyframes swing{0%{opacity:0;transform:translateY(150px) rotate(9deg)}65%{opacity:1;transform:translateY(-9px) rotate(-1.6deg)}100%{transform:none}}
@keyframes ring{from{opacity:.7;transform:scale(.2)}to{opacity:0;transform:scale(3.4)}}@keyframes sweep{0%{transform:translateX(-260px)}22%,100%{transform:translateX(420px)}}
.ring{opacity:0;transform-box:fill-box;transform-origin:center}"""
    d = .9 + i * .16
    body = f"""<defs><clipPath id="k"><path d="M4 12H272V252H4Z"/></clipPath></defs>
<g style="transform-box:fill-box;transform-origin:center bottom;animation:swing .9s cubic-bezier(.3,.7,.3,1) {d:.2f}s both"><path d="M4 12H272V252H4Z" fill="{bg}"/>
<g clip-path="url(#k)"><circle class="ring" style="animation:ring 1.1s ease-out {d + .8:.2f}s" cx="272" cy="12" r="42" fill="none" stroke="{ink}" stroke-width="3"/>
<path class="anim" style="animation:sweep 7s ease-in-out {d + 1.6:.2f}s infinite both" d="M0 0H46L-34 260H-80Z" fill="#fff" fill-opacity=".22"/></g>
<text class="d" x="22" y="56" font-size="34" fill="{ink}">{title}</text>"""
    y = 92
    for head, lines in items:
        body += f'<text class="b" x="22" y="{y}" font-size="19" fill="{ink}">{head}</text>'
        for line in lines:
            y += 23
            body += f'<text x="22" y="{y}" font-size="18" fill="{ink}">{line}</text>'
        y += 34
    svg(name, 276, 262, body + "</g>", f"{title}: " + ". ".join(f"{h}, {' '.join(l)}" for h, l in items), css)


def repo(c, suffix, i, name, title, lines, stack, color, public):
    css = "@keyframes nudge{50%{transform:translateX(7px)}}.go{animation:nudge 1.8s ease-in-out infinite}"
    foot = (f'<text class="b go" x="464" y="98" font-size="22" fill="{c["besttext"]}">→</text>' if public
            else f'<text x="464" y="96" font-size="17" fill="{c["mute"]}">Gizli depo</text>')
    body = f"""<g class="rise" style="animation-delay:{2.6 + i * .15:.2f}s"><path d="M0 8H24V104H0Z" fill="{color}"/>
<text class="d" x="44" y="42" font-size="28" fill="{c['ink']}">{title}</text><text x="44" y="78" font-size="17" fill="{c['mute']}">{stack}</text>
<text x="464" y="40" font-size="19" fill="{c['ink']}">{lines[0]}</text><text x="464" y="66" font-size="19" fill="{c['ink']}">{lines[1]}</text>
{foot}</g>"""
    svg(name + suffix, 846, 112, body, f"{title}: {' '.join(lines)}. {stack}", css)


def preview():
    """STATIC=1: README'nin iki temadaki son karesini tek sayfada gösterir."""
    def page(dark):
        md = (ROOT / "README.md").read_text(encoding="utf-8").replace("./cards/", "./").replace("./roket-3d", "../cards/roket-3d")
        md = re.sub(r"<source[^>]*>", "", md)
        if dark:
            md = re.sub(r'(<picture><img src="\./[\w-]+)\.svg', r"\1-dark.svg", md)
        return f'<div style="background:{"#0d1117" if dark else "#fff"}">{md.replace(chr(10) * 2, "<br><br>")}</div>'
    (CARDS / "index.html").write_text(
        '<!doctype html><meta charset="utf-8"><title>README son kare</title><style>body{margin:0;display:flex}div{width:846px;padding:32px}'
        "img{max-width:100%;vertical-align:middle}</style>" + page(False) + page(True), encoding="utf-8")


def main():
    if "--fetch" in sys.argv:
        fetch()
    data = json.loads(DATA.read_text(encoding="utf-8"))
    days = dict(sorted(data["days"].items()))
    CARDS.mkdir(exist_ok=True)
    for c, suffix in ((LIGHT, ""), (DARK, "-dark")):
        hero(c, suffix)
        graph(c, suffix, days, data["sample"])
        months(c, suffix, days, sample=data["sample"])
        for i, item in enumerate(REPOS):
            repo(c, suffix, i, *item)
    for i, t in enumerate(TILES):
        tile(i, *t)
    if STATIC:
        preview()


if __name__ == "__main__":
    main()
