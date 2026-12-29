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


def hero():
    """Altı roket videosunun siyah üst kenarına bitişir, o yüzden boşluk bırakmaz."""
    photo = base64.b64encode((ROOT / "assets" / "foto.jpg").read_bytes()).decode()
    body = (f'<path d="M0 0H846V300H0Z"/><clipPath id="p"><circle cx="702" cy="146" r="104"/></clipPath>'
            f'<image x="598" y="42" width="208" height="208" clip-path="url(#p)" href="data:image/jpeg;base64,{photo}"/>'
            + text(32, 138, 132, NAME, cls="d"))
    for i, line in enumerate(TAGLINE):
        body += text(38, 194 + i * 34, 28, line)
    svg("hero", 846, 300, body + text(38, 268, 18, SCHOOL, MUTE), f"{NAME}. {' '.join(TAGLINE)}")


def station():
    """Uçuş yayı bir çizimdir, gerçek uçuş verisi değildir."""
    arc = "M400 262C470 40 560 40 610 40C680 40 750 130 800 262"
    body = f"""<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".42"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>
<path d="M0 12H846V312H0Z"/><g transform="translate(0 12)"><path d="{arc}Z" fill="url(#g)"/>
<path d="{arc}" fill="none" stroke="{WHITE}" stroke-width="3"/><path d="M380 262H820" stroke="{MUTE}" stroke-width="1.5"/>
<circle cx="610" cy="40" r="7" fill="{ORANGE}"/><circle class="anim" r="6" fill="{YELLOW}"><animateMotion dur="7s" repeatCount="indefinite" path="{arc}"/></circle>
{text(610, 78, 18, "Tepe noktası", anchor="middle")}{text(400, 286, 18, "Fırlatma", MUTE, anchor="middle")}{text(800, 286, 18, "İniş", MUTE, anchor="middle")}
{text(32, 74, 44, "Yer", cls="d")}{text(32, 122, 44, "İstasyonu", cls="d")}
{text(32, 172, 21, "Roketin uçuş kontrol yazılımı")}{text(32, 200, 21, "ve uçuşu yerden izleyen ekran.")}
{text(32, 262, 18, "STM32, C++, TypeScript", MUTE)}</g>"""
    svg("istasyon", 846, 312, body, "Yer İstasyonu: roketin uçuş kontrol yazılımı ve uçuşu yerden izleyen ekran")


def panel(name, right, title, lines, stack, art, css=""):
    """Yarım genişlik. README'de yan yana boşluksuz durur, aradaki 12 birimlik oluk çizimin içindedir."""
    body = (f'<g transform="translate({6 if right else 0} 12)"><path d="M0 0H417V336H0Z"/>{art}'
            f'{text(28, 232, 34, title, cls="d")}{text(28, 264, 20, lines[0])}{text(28, 290, 20, lines[1])}{text(28, 318, 17, stack, MUTE)}</g>')
    svg(name, 423, 348, body, f"{title}: {' '.join(lines)}", css)


def similix():
    art = "".join(text(28, y, 34, f'Ücret iade <tspan fill="{color}">{end}</tspan>', cls="b")
                  for y, end, color in ((82, "edilir", BLUE), (150, "edilmez", ORANGE)))
    panel("similix", False, "Similix", ["Kelimeler neredeyse aynı, anlam zıt.", "Similix aradaki farkı yakalar."], "Python, Türkçe öncelikli, yerelde çalışır", art)


def attack():
    rnd, art = random.Random(4), ""
    for i in range(95):  # katalogdaki 95 teknik; sağa gittikçe başkalaşır
        col, row = divmod(i, 5)
        turn, x, y = rnd.uniform(-1, 1) * col * 7, 36 + col * 19.1, 44 + row * 30
        color = ORANGE if abs(turn) > 60 else YELLOW if abs(turn) > 22 else WHITE
        art += f'<path d="M0-10V10" transform="translate({x:.1f} {y}) rotate({turn:.0f})" stroke="{color}" stroke-width="4"/>'
    panel("attack-mutation", True, "Attack Mutation", ["95 gerçek saldırı tekniğini çeşitlendirip", "tespit sistemlerini sınar."], "Python, MITRE ATT&amp;CK", art)


def jarvis():
    art = text(28, 82, 34, "Instagram'ı aç", cls="b")
    for i in range(46):
        h = 6 + 46 * abs(math.sin(i * .55) * math.sin(i * .17 + .3))
        art += f'<path class="w" style="animation-delay:-{i * .13:.2f}s" d="M{30 + i * 8} {138 - h / 2:.1f}v{h:.1f}" stroke="{BLUE}" stroke-width="4"/>'
    panel("jarvis", False, "JARVIS", ["Sohbet eden, web'de araştıran ve", "Mac'i yöneten yapay zekâ asistanı."], "Python, TypeScript, React", art,
          "@keyframes w{50%{transform:scaleY(.35)}}.w{transform-box:fill-box;transform-origin:center;animation:w 1.8s ease-in-out infinite}")


def route():
    """Mahalle dokusu temsilidir, gerçek harita değildir."""
    rnd = random.Random(11)
    pts = {(c, r): (c * 41.7 + (rnd.uniform(-13, 13) if 0 < c < 10 else 0), r * 36 + (rnd.uniform(-11, 11) if 0 < r < 5 else 0))
           for c in range(11) for r in range(6)}
    art = ""
    for c in range(10):
        for r in range(5):
            risk = max(0, 1 - math.hypot(c - 4.6, (r - 1.6) * 1.5) / 3.3)
            quad = " ".join(f"{x:.0f},{y:.0f}" for x, y in (pts[c, r], pts[c + 1, r], pts[c + 1, r + 1], pts[c, r + 1]))
            art += f'<polygon points="{quad}" fill="{ORANGE if risk else "#26313d"}" fill-opacity="{.25 + risk * .75 if risk else 1:.2f}" stroke="#000" stroke-width="3"/>'
    art = f'<clipPath id="m"><path d="M0 0H417V180H0Z"/></clipPath><g clip-path="url(#m)">{art}</g>'
    art += (f'<path d="M36 92L376 66" stroke="{WHITE}" stroke-width="4" stroke-dasharray="3 9" stroke-linecap="round"/>'
            f'<path d="M36 92L84 146L176 160L276 152L334 112L376 66" fill="none" stroke="#000" stroke-width="12" stroke-linejoin="round"/>'
            f'<path d="M36 92L84 146L176 160L276 152L334 112L376 66" fill="none" stroke="{BLUE}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>'
            f'<circle cx="36" cy="92" r="9" fill="{WHITE}"/><circle cx="376" cy="66" r="9" fill="{WHITE}"/>')
    panel("safe-route", True, "Safe Route", ["İstanbul'da deprem riski yüksek", "mahalleleri dolanan rotayı bulur."], "FastAPI, React, Leaflet", art)


def ascent(days):
    """Katkıların birikimli toplamı: her katkı eğriyi yükseltir."""
    total, run, pts = sum(days.values()), 0, []
    left, right, floor, height = 32, 790, 252, 150
    step = (right - left) / max(len(days) - 1, 1)
    ticks = ""
    for i, (iso, n) in enumerate(days.items()):
        run += n
        pts.append(f"{left + i * step:.1f} {floor - run / max(total, 1) * height:.1f}")
        if iso.endswith("-01"):
            ticks += text(f"{left + i * step:.1f}", 280, 17, MONTHS[int(iso[5:7]) - 1], MUTE)
    line, end = "M" + "L".join(pts), pts[-1].split()
    body = f"""<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{BLUE}" stop-opacity=".5"/><stop offset="1" stop-color="{BLUE}" stop-opacity="0"/></linearGradient></defs>
<path d="M0 12H846V312H0Z"/><g transform="translate(0 12)"><path d="{line}V{floor}H{left}Z" fill="url(#g)"/><path d="{line}" fill="none" stroke="{WHITE}" stroke-width="3" stroke-linejoin="round"/>
<circle cx="{end[0]}" cy="{end[1]}" r="7" fill="{ORANGE}"/>{text(32, 62, 34, f"Son 12 ayda {total} katkı", cls="d")}{ticks}</g>"""
    svg("katkilar", 846, 312, body, f"Son 12 ayda {total} katkı")


def main():
    if "--fetch" in sys.argv:
        fetch()
    days = dict(sorted(json.loads(DATA.read_text(encoding="utf-8"))["days"].items()))
    CARDS.mkdir(exist_ok=True)
    for draw in (hero, station, similix, attack, jarvis, route):
        draw()
    ascent(days)


if __name__ == "__main__":
    main()
