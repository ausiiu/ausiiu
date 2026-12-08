import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
USER = "ausiiu"

def api(*args):
    result = subprocess.run(
        ["gh", "api", *args],
        check=True, capture_output=True, encoding="utf-8"
    )
    return json.loads(result.stdout)

profile = api(f"users/{USER}")

repos = api(
    f"users/{USER}/repos?per_page=100",
    "--paginate", "--slurp"
)
repos = [r for page in repos for r in page if not r["private"]]

query = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      commitContributionsByRepository(maxRepositories: 100) {
        repository { isPrivate }
        contributions(first: 100) {
          nodes { occurredAt commitCount }
          pageInfo { hasNextPage }
        }
      }
    }
  }
}
"""

now = datetime.now(timezone.utc)
start = now.date() - timedelta(days=364)
counts = {}

for offset in range(0, 365, 90):
    first = start + timedelta(days=offset)
    last = min(first + timedelta(days=89), now.date())
    end = min(last.isoformat() + "T23:59:59Z",
              now.strftime("%Y-%m-%dT%H:%M:%SZ"))

    response = api(
        "graphql", "-f", f"query={query}",
        "-f", f"login={USER}",
        "-f", f"from={first.isoformat()}T00:00:00Z",
        "-f", f"to={end}"
    )

    groups = response["data"]["user"]["contributionsCollection"]["commitContributionsByRepository"]
    if len(groups) >= 100:
        raise RuntimeError("Repository limit reached")

    for group in groups:
        if group["repository"]["isPrivate"]:
            continue
        contribution = group["contributions"]
        if contribution["pageInfo"]["hasNextPage"]:
            raise RuntimeError("Additional pages required")
        for node in contribution["nodes"]:
            day = node["occurredAt"][:10]
            if first.isoformat() <= day <= last.isoformat():
                counts[day] = counts.get(day, 0) + node["commitCount"]

data = {
    "username": USER,
    "public_repos": profile["public_repos"],
    "followers": profile["followers"],
    "following": profile["following"],
    "stars": sum(r["stargazers_count"] for r in repos),
    "created_at": profile["created_at"],
    "public_commits": sum(counts.values()),
    "active_days": len(counts),
    "daily_commits": counts
}

output = ROOT / "tools/profile/public-data.json"
output.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(json.dumps(data, indent=2))
print("SUCCESS: Public profile data collected.")
