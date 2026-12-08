import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "assets/v2"

data = json.loads(
    (ROOT / "tools/profile/public-data.json").read_text(encoding="utf-8")
)

def save_svg(path, content):
    ET.fromstring(content)
    path.write_text(content, encoding="utf-8")

# =========================
# UPDATE STATS
# =========================
stats_path = ASSETS / "stats.svg"
stats = stats_path.read_text(encoding="utf-8-sig")

metrics = [
    (66, 112, data["public_repos"]),
    (468, 112, data["stars"]),
    (66, 202, data["followers"]),
    (468, 202, data["following"])
]

for x, y, value in metrics:
    pattern = rf'(<text x="{x}" y="{y}">)\d+(</text>)'
    stats, count = re.subn(
        pattern,
        lambda m: m.group(1) + f"{value:02d}" + m.group(2),
        stats
    )
    if count != 1:
        raise RuntimeError("Invalid statistics template")

save_svg(stats_path, stats)

# =========================
# RENDER ANIMATED CITY
# =========================
counts = {k: int(v) for k, v in data["daily_commits"].items()}
today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)

tiles = []
total = 0
active = 0

for depth in range(38):
    for col in range(19):
        row = depth - col
        i = row * 19 + col

        if not (0 <= row < 20 and 0 <= i < 365):
            continue

        day = (start + timedelta(days=i)).isoformat()
        n = counts.get(day, 0)

        total += n
        if n > 0:
            active += 1

        x = 440 + (col - row) * 17
        y = 145 + depth * 6

        tiles.append(f'<g transform="translate({x} {y})">')
        tiles.append(f'<title>{day}: {n} public commits</title>')

        # base tile
        base_fill = "#132437" if n == 0 else "#17344a"
        tiles.append(
            f'<path d="M0 -5L15 0 0 5 -15 0Z" fill="{base_fill}" stroke="#2a4e68" stroke-width=".6"/>'
        )

        if n > 0:
            h = 20 + min(120, n * 18)

            # building body
            tiles.append(f'<path d="M-13 0V{-h}L0 {-h+4}V4Z" fill="#174664"/>')
            tiles.append(f'<path d="M0 {-h+4}L13 {-h}V0L0 4Z" fill="#102c42"/>')
            tiles.append(f'<path d="M0 {-h-4}L13 {-h} 0 {-h+4} -13 {-h}Z" fill="#39a6c8"/>')

            # windows
            level = 0
            for k in range(10, h - 6, 10):
                delay = round((level % 5) * 0.35, 2)

                tiles.append(
                    f"""<rect x="-10" y="{-k}" width="4" height="2.2" fill="#7cf3ff" opacity=".95">
<animate attributeName="opacity" values=".15;1;.15" dur="2.6s" begin="{delay}s" repeatCount="indefinite"/>
</rect>"""
                )
                tiles.append(
                    f"""<rect x="-4" y="{-k+2}" width="4" height="2.2" fill="#7cf3ff" opacity=".95">
<animate attributeName="opacity" values="1;.2;1" dur="3.1s" begin="{delay + 0.2}s" repeatCount="indefinite"/>
</rect>"""
                )
                tiles.append(
                    f"""<rect x="4" y="{-k+1}" width="4" height="2.2" fill="#7cf3ff" opacity=".95">
<animate attributeName="opacity" values=".25;1;.25" dur="2.8s" begin="{delay + 0.4}s" repeatCount="indefinite"/>
</rect>"""
                )
                level += 1

            # top beacon for active building
            tiles.append(
                f"""<circle cx="0" cy="{-h-8}" r="2.5" fill="#69e6ff">
<animate attributeName="opacity" values=".25;1;.25" dur="1.6s" repeatCount="indefinite"/>
</circle>"""
            )
            tiles.append(
                f"""<circle cx="0" cy="{-h-8}" r="5" fill="none" stroke="#69e6ff" stroke-width=".8" opacity=".7">
<animate attributeName="r" values="2;7;2" dur="2.4s" repeatCount="indefinite"/>
<animate attributeName="opacity" values=".7;0;.7" dur="2.4s" repeatCount="indefinite"/>
</circle>"""
            )

        tiles.append('</g>')

if total != data["public_commits"] or active != data["active_days"]:
    raise RuntimeError("Contribution totals mismatch")

stars = []
for i in range(85):
    cx = (i * 137) % 780 + 50
    cy = (i * 47) % 85 + 70
    r = 0.7 if i % 5 else 1.2
    dur = 2.5 + (i % 6) * 0.7
    begin = (i % 7) * 0.3
    stars.append(
        f"""<circle cx="{cx}" cy="{cy}" r="{r}" fill="#bfe8ff" opacity=".22">
<animate attributeName="opacity" values=".08;.75;.08" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"/>
</circle>"""
    )

clouds = """
<g opacity=".16">
  <ellipse cx="170" cy="102" rx="36" ry="10" fill="#d9ecff">
    <animate attributeName="cx" values="140;220;140" dur="30s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="200" cy="99" rx="28" ry="8" fill="#d9ecff">
    <animate attributeName="cx" values="170;250;170" dur="30s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="145" cy="107" rx="24" ry="7" fill="#d9ecff">
    <animate attributeName="cx" values="115;195;115" dur="30s" repeatCount="indefinite"/>
  </ellipse>
</g>

<g opacity=".12">
  <ellipse cx="620" cy="126" rx="42" ry="11" fill="#d9ecff">
    <animate attributeName="cx" values="650;560;650" dur="38s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="655" cy="123" rx="30" ry="8" fill="#d9ecff">
    <animate attributeName="cx" values="685;595;685" dur="38s" repeatCount="indefinite"/>
  </ellipse>
  <ellipse cx="592" cy="130" rx="24" ry="7" fill="#d9ecff">
    <animate attributeName="cx" values="622;532;622" dur="38s" repeatCount="indefinite"/>
  </ellipse>
</g>
"""

jet = """
<defs>
  <path id="jetPath" d="M-120 96 C 110 42, 300 58, 470 80 S 780 120, 980 84"/>
</defs>

<g opacity=".96">
  <path d="M-42 112 C 40 70, 110 60, 200 66" fill="none" stroke="#8fdcff" stroke-width="2" opacity=".18"/>
  <g>
    <path d="M0 0 L22 6 L0 12 L6 6 Z" fill="#d8e6f5"/>
    <path d="M3 6 L-8 2 L-2 6 L-8 10 Z" fill="#91b5d4"/>
    <path d="M11 6 L2 -5 L8 6 L2 17 Z" fill="#bcd7ee"/>
    <circle cx="-9" cy="6" r="2" fill="#ff8a3d">
      <animate attributeName="opacity" values=".35;1;.35" dur=".35s" repeatCount="indefinite"/>
    </circle>
    <animateMotion dur="16s" repeatCount="indefinite" rotate="auto">
      <mpath href="#jetPath"/>
    </animateMotion>
  </g>
</g>
"""

radar = """
<g transform="translate(720 258)">
  <rect x="-4" y="-14" width="8" height="18" rx="1" fill="#174664"/>
  <circle cx="0" cy="-18" r="4" fill="#69e6ff" opacity=".9">
    <animate attributeName="opacity" values=".35;1;.35" dur="1.4s" repeatCount="indefinite"/>
  </circle>
  <g>
    <line x1="0" y1="-18" x2="24" y2="-36" stroke="#69e6ff" stroke-width="1.5" opacity=".85"/>
    <animateTransform attributeName="transform" type="rotate" from="0 0 -18" to="360 0 -18" dur="4s" repeatCount="indefinite"/>
  </g>
  <circle cx="0" cy="-18" r="28" fill="none" stroke="#69e6ff" stroke-width=".8" opacity=".14"/>
</g>
"""

moon = """
<g>
  <circle cx="775" cy="104" r="22" fill="#d8e8f7" opacity=".95"/>
  <circle cx="775" cy="104" r="40" fill="#c8e8ff" opacity=".08">
    <animate attributeName="r" values="34;46;34" dur="4.8s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values=".05;.16;.05" dur="4.8s" repeatCount="indefinite"/>
  </circle>
</g>
"""


decorations_v21 = '''
<g id="traffic">
  <circle r="3" fill="#00d9ff">
    <animateMotion
      path="M440 140L761 253L423 372L102 259Z"
      dur="22s" repeatCount="indefinite"/>
  </circle>
  <circle r="3" fill="#ffb347">
    <animateMotion
      path="M423 372L761 253L440 140L102 259Z"
      dur="29s" repeatCount="indefinite"/>
  </circle>
</g>

<g>
  <ellipse rx="11" ry="5" fill="#8295ad"/>
  <path d="M-8 0H-23V-5" stroke="#8295ad" fill="none"/>
  <ellipse cx="5" rx="5" ry="3" fill="#69e6ff"/>
  <g>
    <path d="M-18 -8H18" stroke="#c8d9e5"/>
    <animateTransform attributeName="transform"
      type="scale" values="1 1;.1 1;1 1"
      dur=".12s" repeatCount="indefinite"/>
  </g>
  <animateMotion
    path="M180 156Q440 105 650 150Q440 180 180 156Z"
    dur="25s" repeatCount="indefinite"/>
</g>

<g opacity="0">
  <path d="M0 0L-28 -12" stroke="#bfe8ff" stroke-width="2"/>
  <circle r="2" fill="#ffffff"/>
  <animateMotion path="M180 70L570 145"
    dur="12s" repeatCount="indefinite"/>
  <animate attributeName="opacity"
    values="0;1;0;0" keyTimes="0;.06;.13;1"
    dur="12s" repeatCount="indefinite"/>
</g>

<g transform="translate(790 310)">
  <path d="M-7 0L0 -35L7 0M-5 -10H5M-3 -20H3"
    fill="none" stroke="#537e96"/>
  <circle cy="-35" r="3" fill="#ff3344">
    <animate attributeName="opacity"
      values="1;.1;1" dur="1.8s"
      repeatCount="indefinite"/>
  </circle>
</g>
'''

city = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="440" viewBox="0 0 880 440">
<title>AUSIIU Contribution City</title>
<style>
text{{font-family:Consolas, Menlo, monospace}}
@media (prefers-reduced-motion: reduce) {{
  * {{
    animation: none !important;
  }}
}}
</style>

<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#040913"/>
    <stop offset="100%" stop-color="#08172e"/>
  </linearGradient>
  <linearGradient id="groundLeft" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#0b182b"/>
    <stop offset="100%" stop-color="#0f2840"/>
  </linearGradient>
  <linearGradient id="groundRight" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#14344d"/>
    <stop offset="100%" stop-color="#0e2439"/>
  </linearGradient>
</defs>

<rect x="12" y="0" width="856" height="440" fill="url(#sky)" stroke="#00d9ff"/>

{''.join(stars)}
{clouds}
{moon}
{jet}

<text x="48" y="40" font-size="22" font-weight="bold" fill="#f0fbff">
  <tspan fill="#00d9ff">~/</tspan>contribution_city
</text>
<text x="832" y="40" text-anchor="end" font-size="12" fill="#8b949e">// 02</text>
<path d="M48 55H832" stroke="#00d9ff" opacity=".3"/>

<path d="M440 140L761 253 423 372 102 259Z" fill="#0c1424" stroke="#266582"/>
<path d="M102 259L423 372V384L102 271Z" fill="url(#groundLeft)"/>
<path d="M423 372L761 253V265L423 384Z" fill="url(#groundRight)"/>

{''.join(tiles)}

{radar}
{decorations_v21}

<path d="M48 396H832" stroke="#00d9ff" opacity=".3"/>
<text x="48" y="420" font-size="13" fill="#00d9ff">365 DAYS // {total} COMMITS // {active} ACTIVE DAYS</text>
<text x="832" y="420" text-anchor="end" font-size="11" fill="#8b949e">PUBLIC DATA</text>
</svg>
"""

save_svg(ASSETS / "contribution-city.svg", city)

print("SUCCESS: Statistics updated.")
print("SUCCESS: Contribution city rendered.")
print(f"Validated: {total} public commits, {active} active days.")
print("Animated elements: jet, stars, clouds, moon glow, radar, building lights.")
