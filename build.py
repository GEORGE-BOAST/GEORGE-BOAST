"""Draws profile.svg. Age comes from the BIRTHDATE environment variable (YYYY-MM-DD)."""
import os
from datetime import date

born = date.fromisoformat(os.environ["BIRTHDATE"])
today = date.today()
age = today.year - born.year - ((today.month, today.day) < (born.month, born.day))

W, GAP, R = 1200, 16, 22
FONT = "-apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"

# x, y, w, h, big word, caption, big size, blobs [(cx, cy, r, colour, opacity)]
y2, y3 = 300 + GAP, 300 + GAP + 230 + GAP
TILES = [
    (0, 0, 1200, 300, "George Boast", "", 108,
     [(200, 40, 200, "#4338ca", .85), (1000, 90, 220, "#0d9488", .75), (620, 330, 170, "#e11d48", .45)]),
    (0, y2, 290, 230, str(age), "Years old", 128,
     [(250, 30, 130, "#e11d48", .55), (20, 240, 110, "#7c3aed", .5)]),
    (290 + GAP, y2, 420, 230, "Dubai", "Home", 84,
     [(380, 20, 150, "#f59e0b", .6), (60, 250, 120, "#e11d48", .35)]),
    (290 + 420 + 2 * GAP, y2, 1200 - 290 - 420 - 2 * GAP, 230, "Commodities", "Multi-strategy hedge fund", 60,
     [(60, 10, 150, "#0d9488", .7), (430, 240, 140, "#2563eb", .5)]),
    (0, y3, 470, 230, "Cards", "Any game going", 84,
     [(420, 220, 160, "#7c3aed", .7), (40, 10, 110, "#2563eb", .45)]),
    (470 + GAP, y3, 1200 - 470 - GAP, 230, "Always building", "Open source and private projects", 70,
     [(640, 20, 170, "#4338ca", .75), (120, 250, 140, "#0d9488", .5)]),
]
H = y3 + 230

out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="George Boast">
  <defs>
    <filter id="blur" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="55"/></filter>
    <linearGradient id="shade" x1="0" y1="0" x2="0" y2="1"><stop offset="0.2" stop-color="#08080c" stop-opacity="0"/><stop offset="1" stop-color="#08080c" stop-opacity="0.8"/></linearGradient>
    <style>
      .big {{ font-family: {FONT}; font-weight: 800; fill: #fff; }}
      .cap {{ font: 500 25px {FONT}; fill: #fff; fill-opacity: .62; }}
      .d0 {{ animation: m0 17s ease-in-out infinite alternate; }}
      .d1 {{ animation: m1 22s ease-in-out infinite alternate; }}
      .d2 {{ animation: m2 26s ease-in-out infinite alternate; }}
      @keyframes m0 {{ to {{ transform: translate(70px, 35px); }} }}
      @keyframes m1 {{ to {{ transform: translate(-80px, -30px); }} }}
      @keyframes m2 {{ to {{ transform: translate(50px, -50px); }} }}
      @media (prefers-reduced-motion: reduce) {{ .d0, .d1, .d2 {{ animation: none; }} }}
    </style>''']
for i, (x, y, w, h, *_ ) in enumerate(TILES):
    out.append(f'    <clipPath id="c{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{R}"/></clipPath>')
out.append("  </defs>")
for i, (x, y, w, h, big, cap, size, blobs) in enumerate(TILES):
    out.append(f'  <g clip-path="url(#c{i})">')
    out.append(f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#08080c"/>')
    out.append('    <g filter="url(#blur)">' + "".join(
        f'<circle class="d{(i + k) % 3}" cx="{x + cx}" cy="{y + cy}" r="{r}" fill="{c}" fill-opacity="{o}"/>'
        for k, (cx, cy, r, c, o) in enumerate(blobs)) + "</g>")
    out.append(f'    <rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#shade)"/>')
    pad = 60 if i == 0 else 34
    base = y + h - (62 if cap else 58)
    out.append(f'    <text class="big" x="{x + pad}" y="{base}" style="font-size:{size}px;letter-spacing:{-size * 0.035:.1f}px">{big}</text>')
    if cap:
        out.append(f'    <text class="cap" x="{x + pad + 2}" y="{y + h - 26}">{cap}</text>')
    out.append("  </g>")
    out.append(f'  <rect x="{x + .5}" y="{y + .5}" width="{w - 1}" height="{h - 1}" rx="{R}" fill="none" stroke="#fff" stroke-opacity="0.08"/>')
out.append("</svg>")
open("profile.svg", "w").write("\n".join(out) + "\n")
print("age", age)
