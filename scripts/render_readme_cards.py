#!/usr/bin/env python3
"""Profil README görsellerini çizer. Yalnızca standart kütüphane kullanır.

  python scripts/render_readme_cards.py            data/contributions.json ile çizer
  python scripts/render_readme_cards.py --fetch    önce GitHub'dan veriyi çeker

--fetch için GH_LOGIN ve GITHUB_TOKEN ortam değişkenleri gerekir (Action bunları verir).
"""
import base64
import json
import math
import os
import random
import sys
import urllib.request
from datetime import date, datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "contributions.json"
CARDS = ROOT / "cards"

# ---- Metinler: burayı değiştir, sonra betiği çalıştır ----
NAME = "Yakup"
TAGLINE = ["Gömülü yazılım ve yapay zekâ", "geliştiriyorum."]
SCHOOL = "İstanbul Medipol Üniversitesi, Yönetim Bilişim Sistemleri"
# -----------------------------------------------------------

MONTHS = ["Oca", "Şub", "Mar", "Nis", "May", "Haz", "Tem", "Ağu", "Eyl", "Eki", "Kas", "Ara"]
# Renkler roket videosundan: gövde, gölge, atmosfer, gövdedeki iki şerit
WHITE, MUTE, BLUE, ORANGE, YELLOW = "#eef0f2", "#a3adb8", "#58a9f5", "#f0633a", "#f2b63c"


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
    DATA.write_text(json.dumps({"days": days}, indent=0) + "\n", encoding="utf-8")


def font(name, family, weight):
    b64 = base64.b64encode((ROOT / "fonts" / f"{name}.woff").read_bytes()).decode()
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff;base64,{b64}) format('woff')}}"


FONTS = font("display", "D", 800) + font("bold", "T", 700) + font("text", "T", 500)
BASE = """text{font-family:T,Arial,sans-serif;font-weight:500}.d{font-family:D,Arial,sans-serif;font-weight:800}.b{font-weight:700}
@media (prefers-reduced-motion:reduce){*{animation:none!important}.anim{display:none}}
"""


def svg(name, w, h, body, title, css=""):
    (CARDS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" lang="tr">'
        f"<title>{title}</title><style>{FONTS}{BASE}{css}</style>{body}</svg>\n", encoding="utf-8")


def text(x, y, size, content, fill=WHITE, cls="", anchor="start"):
    return f'<text class="{cls}" x="{x}" y="{y}" font-size="{size}" fill="{fill}" text-anchor="{anchor}">{content}</text>'


def project(x, y, title, lines, stack):
    out = text(x, y, 36, title, cls="d")
    for i, line in enumerate(lines):
        out += text(x, y + 42 + i * 31, 24, line)
    return out + text(x, y + 46 + len(lines) * 31, 19, stack, MUTE)


def hero():
    """Altı roket videosunun siyah üst kenarına bitişir, o yüzden boşluk bırakmaz."""
    photo = base64.b64encode((ROOT / "assets" / "foto.jpg").read_bytes()).decode()
    body = (f'<path d="M0 0H846V300H0Z"/><radialGradient id="f"><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="p"><circle cx="700" cy="150" r="124" fill="url(#f)"/></mask>'
            f'<image x="576" y="26" width="248" height="248" mask="url(#p)" href="data:image/jpeg;base64,{photo}"/>'
            + text(32, 138, 132, NAME, cls="d"))
    for i, line in enumerate(TAGLINE):
        body += text(38, 194 + i * 34, 28, line)
    svg("giris", 846, 300, body + text(38, 268, 18, SCHOOL, MUTE), f"{NAME}. {' '.join(TAGLINE)}")


def flight(days):
    """Tek sahne: videoda düşen kademeden çıkan hat bütün projelerden geçip katkı eğrisi olur.

    Uçuş yayı ve mahalle dokusu temsilidir; yalnızca katkı eğrisi gerçek veridir.
    """
    rnd = random.Random(7)
    sky = "".join(f'<circle cx="{rnd.uniform(0, 846):.0f}" cy="{y:.0f}" r="{rnd.uniform(.6, 1.7):.1f}" fill="#fff" opacity="{.7 * (1 - y / 1300):.2f}"/>'
                  for y in (rnd.uniform(90, 1250) for _ in range(90)))

    # Yer İstasyonu: uçuş yayı
    line = "M70 0C70 140 20 310 90 310C150 310 170 90 260 90"
    art = (f'<circle cx="260" cy="90" r="7" fill="{ORANGE}"/>' + text(260, 66, 19, "Tepe noktası", anchor="middle")
           + project(480, 120, "Yer İstasyonu", ["Roketin uçuş kontrol", "yazılımı ve uçuşu yerden", "izleyen ekran."], "STM32, C++, TypeScript"))
    # Similix: aynı hat ikinci cümlenin altından ters yöne döner
    line += "C350 90 330 466 440 466H770C830 466 830 566 770 566H440"
    art += "".join(text(440, y, 38, f'Ücret iade <tspan fill="{color}">{end}</tspan>', cls="b")
                   for y, end, color in ((450, "edilir", BLUE), (550, "edilmez", ORANGE)))
    art += project(32, 440, "Similix", ["Kelimeler neredeyse", "aynı, anlam zıt.", "Aradaki farkı yakalar."], "Python, yerelde çalışır")
    # Attack Mutation: katalogdaki 95 teknik, ilerledikçe başkalaşır
    line += "C360 566 400 652 280 652H110C10 652 10 740 44 740"
    for row in range(5):
        y, ltr = 740 + row * 40, row % 2 == 0
        line += "H404" if ltr else "H44"
        if row < 4:
            line += f"C{434 if ltr else 14} {y} {434 if ltr else 14} {y + 40} {404 if ltr else 44} {y + 40}"
        for col in range(19):
            i = row * 19 + col
            turn = rnd.uniform(-1, 1) * min(i * 1.3, 72)
            color = ORANGE if abs(turn) > 55 else YELLOW if abs(turn) > 18 else WHITE
            x = 44 + col * 20 if ltr else 404 - col * 20
            art += (f'<g transform="translate({x} {y})"><path class="tick" style="--r:{turn:.0f}deg;animation-delay:{i * .03:.2f}s" d="M0-13V13" '
                    f'stroke="{color}" stroke-width="4"/></g>')
    art += project(480, 770, "Attack Mutation", ["95 gerçek saldırı", "tekniğini çeşitlendirip", "tespit sistemlerini sınar."], "Python, MITRE ATT&amp;CK")
    # JARVIS: hat ses dalgasına döner
    line += "C450 900 450 950 430 1010C412 1064 400 1150 450 1150"
    wave = lambda phase, amp: "L".join(
        f"{450 + i * 3.4:.1f} {1150 + amp * math.sin(math.pi * i / 100) * math.sin(i * .5 + phase) * (.55 + .45 * math.sin(i * .13)):.1f}" for i in range(101))
    line += "L" + wave(0, 50)
    for amp, dur in ((34, 2.6), (22, 3.8)):
        frames = ";".join("M" + wave(k * math.pi / 2, amp) for k in range(5))
        art += f'<path d="M{wave(1, amp)}" fill="none" stroke="{BLUE}" stroke-opacity=".45" stroke-width="2"><animate attributeName="d" dur="{dur}s" repeatCount="indefinite" values="{frames}"/></path>'
    art += text(450, 1074, 38, "Instagram'ı aç", cls="b")
    art += project(32, 1100, "JARVIS", ["Sohbet eden, web'de", "araştıran ve Mac'i", "yöneten asistan."], "Python, TypeScript, React")
    # Safe Route: hat riskli mahallelerin çevresinden dolanır
    line += "C840 1150 840 1310 760 1310H470C420 1310 404 1340 392 1384L350 1490L272 1552L176 1560L98 1510L62 1420"
    pts = {(c, r): (c * 43 + rnd.uniform(-13, 13), 1270 + r * 42 + rnd.uniform(-13, 13)) for c in range(-1, 12) for r in range(-1, 9)}
    tiles = ""
    for c in range(-1, 11):
        for r in range(-1, 8):
            risk = max(0, 1 - math.hypot(c - 4.7, (r - 2.9) * 1.25) / 3.1)
            quad = " ".join(f"{x:.0f},{y:.0f}" for x, y in (pts[c, r], pts[c + 1, r], pts[c + 1, r + 1], pts[c, r + 1]))
            tiles += (f'<polygon points="{quad}" fill="{ORANGE if risk else "#5d7f9f"}" fill-opacity="{.25 + risk * .75 if risk else .3:.2f}" stroke="#06152a" stroke-width="3"'
                      + (f' class="hot" style="animation-delay:-{risk * 3:.1f}s"/>' if risk > .3 else "/>"))
    art += (f'<radialGradient id="mf"><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>'
            f'<mask id="m"><ellipse cx="226" cy="1436" rx="236" ry="176" fill="url(#mf)"/></mask><g mask="url(#m)">{tiles}</g>'
            f'<path d="M392 1384L62 1420" stroke="{WHITE}" stroke-width="4" stroke-dasharray="1 10" stroke-linecap="round"/>')
    over = f'<circle cx="392" cy="1384" r="9" fill="{WHITE}"/><circle cx="62" cy="1420" r="9" fill="{WHITE}"/>'
    art += project(480, 1410, "Safe Route", ["İstanbul'da deprem riski", "yüksek mahalleleri", "dolanan rotayı bulur."], "FastAPI, React, Leaflet")
    # Katkılar: hat birikimli toplamla yükselir
    total, run, left, right, floor = sum(days.values()), 0, 44, 796, 1990
    step, curve, ticks = (right - left) / max(len(days) - 1, 1), [], ""
    for i, (iso, n) in enumerate(days.items()):
        run += n
        curve.append(f"{left + i * step:.1f} {floor - run / max(total, 1) * 180:.1f}")
        if iso.endswith("-01"):
            ticks += text(f"{left + i * step:.1f}", floor + 32, 19, MONTHS[int(iso[5:7]) - 1])
    line += f"C20 1420 24 1600 24 1700V{floor - 20}Q24 {floor} 44 {floor}L" + "L".join(curve)
    end = curve[-1].split()
    art += (f'<path d="M{"L".join(curve)}V{floor}H{left}Z" fill="url(#g)"/>' + text(60, 1760, 44, f"Son 12 ayda {total} katkı", cls="d") + ticks)
    over += f'<circle class="ping" cx="{end[0]}" cy="{end[1]}" r="9" fill="{YELLOW}"/><circle cx="{end[0]}" cy="{end[1]}" r="8" fill="{YELLOW}"/>'

    stops = "".join(f'<stop offset="{y / 2000:.3f}" stop-color="{c}"/>' for y, c in (
        (0, ORANGE), (90, WHITE), (440, BLUE), (490, BLUE), (550, ORANGE), (640, ORANGE), (740, WHITE), (900, YELLOW), (1090, BLUE), (1700, BLUE), (1900, WHITE)))
    body = f"""<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop/><stop offset=".4" stop-color="#030a16"/><stop offset=".72" stop-color="#0a2444"/><stop offset="1" stop-color="#1f66a8"/></linearGradient>
<linearGradient id="l" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="2000">{stops}</linearGradient>
<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".6"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient>
<clipPath id="c"><path d="M0 0H846V2130Q423 2010 0 2130Z"/></clipPath></defs>
<g clip-path="url(#c)"><path d="M0 0H846V2130H0Z" fill="url(#sky)"/>{sky}
<g fill="none" stroke="#bfe0ff"><path d="M0 2130Q423 2010 846 2130" stroke-width="44" stroke-opacity=".12"/><path d="M0 2130Q423 2010 846 2130" stroke-width="18" stroke-opacity=".25"/><path d="M0 2130Q423 2010 846 2130" stroke-width="6"/></g>
{art}<g fill="none" stroke-linejoin="round" stroke-linecap="round"><path d="{line}" stroke="url(#l)" stroke-width="4"/>
<g class="anim"><path class="run" pathLength="1000" d="{line}" stroke="#fff" stroke-opacity=".28" stroke-width="13"/><path class="run" pathLength="1000" d="{line}" stroke="#fff" stroke-width="5"/></g></g>{over}</g>"""
    css = """.run{stroke-dasharray:22 1100;animation:run 16s linear infinite}@keyframes run{from{stroke-dashoffset:22}to{stroke-dashoffset:-1000}}
.tick{transform:rotate(var(--r));animation:mutate 6s ease-in-out infinite}@keyframes mutate{0%,12%{transform:none}45%,75%{transform:rotate(var(--r))}100%{transform:none}}
.hot{animation:hot 3s ease-in-out infinite}@keyframes hot{50%{opacity:.6}}
.ping{transform-box:fill-box;transform-origin:center;animation:ping 2s ease-out infinite}@keyframes ping{to{transform:scale(4);opacity:0}}"""
    svg("ucus", 846, 2130, body, f"Projeler ve son 12 ayda {total} katkı", css)


def main():
    if "--fetch" in sys.argv:
        fetch()
    days = dict(sorted(json.loads(DATA.read_text(encoding="utf-8"))["days"].items()))
    CARDS.mkdir(exist_ok=True)
    hero()
    flight(days)


if __name__ == "__main__":
    main()
