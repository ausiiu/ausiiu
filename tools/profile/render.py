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
        lambda m: m[1] + f"{value:02d}" + m[2],
        stats
    )
    if count != 1:
        raise RuntimeError("Invalid statistics template")

counts = data["daily_commits"]
today = datetime.now(timezone.utc).date()
start = today - timedelta(days=364)
tiles = []
total = active = 0

for depth in range(38):
    for col in range(19):
        row = depth - col
        i = row * 19 + col

        if not 0 <= row < 20 or not 0 <= i < 365:
            continue

        day = (start + timedelta(days=i)).isoformat()
        n = counts.get(day, 0)
        total += n
        active += int(n > 0)

        x = 440 + (col - row) * 17
        y = 135 + depth * 6
        h = 12 + min(100, n * 15) if n else 0

        tiles.append(f'<g transform="translate({x} {y})">')
        tiles.append(f'<title>{day}: {n} public commits</title>')
        tiles.append('<path d="M0 -5L15 0 0 5 -15 0Z" fill="#142638" stroke="#28475b" stroke-width=".6"/>')

        if n:
            tiles.append(f'<path d="M-13 0V{-h}L0 {-h+4}V4Z" fill="#174664"/>')
            tiles.append(f'<path d="M0 {-h+4}L13 {-h}V0L0 4Z" fill="#102c42"/>')
            tiles.append(f'<path d="M0 {-h-4}L13 {-h} 0 {-h+4} -13 {-h}Z" fill="#39a6c8"/>')

            for k in range(8, h, 8):
                tiles.append(f'<path class="lit" d="M-10 {-k}l6 2 M4 {-k+2}l6 -2" stroke="#69e6ff" stroke-width="2"/>')

        tiles.append("</g>")

if total != data["public_commits"] or active != data["active_days"]:
    raise RuntimeError("Contribution totals mismatch")

city = (ASSETS / "contribution-city-preview.svg").read_text(encoding="utf-8-sig")

city, count = re.subn(
    r'<g transform="translate\(.*?(?=<path d="M48 396H832")',
    lambda m: "\n".join(tiles) + "\n",
    city,
    count=1,
    flags=re.S
)

if count != 1:
    raise RuntimeError("Invalid city template")

city, count = re.subn(
    r'365 DAYS // \d+ COMMITS // \d+ ACTIVE DAYS',
    f"365 DAYS // {total} COMMITS // {active} ACTIVE DAYS",
    city
)

if count != 1:
    raise RuntimeError("Invalid city totals template")

ET.fromstring(stats)
ET.fromstring(city)

save_svg(stats_path, stats)
save_svg(ASSETS / "contribution-city.svg", city)

print("SUCCESS: Statistics updated.")
print("SUCCESS: Contribution city rendered.")
print(f"Validated: {total} public commits, {active} active days.")
