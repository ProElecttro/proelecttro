"""Render public GitHub activity next to the generated contribution snake."""
import json
import os
from collections import Counter
from datetime import date
from html import escape
from pathlib import Path
from urllib.request import Request, urlopen

QUERY = """
query Profile($owner: String!, $after: String) {
  user(login: $owner) {
    contributionsCollection {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
    repositories(first: 100, after: $after, privacy: PUBLIC, ownerAffiliations: [OWNER]) {
      nodes { isFork stargazerCount primaryLanguage { name } }
      pageInfo { hasNextPage endCursor }
    }
  }
}
"""


def fetch(owner):
    repos, cursor = [], None
    while True:
        payload = {"query": QUERY, "variables": {"owner": owner, "after": cursor}}
        request = Request("https://api.github.com/graphql", json.dumps(payload).encode(),
                          {"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                           "Content-Type": "application/json"})
        with urlopen(request, timeout=30) as response:
            result = json.load(response)
        if result.get("errors"):
            raise RuntimeError(result["errors"][0]["message"])
        user = result["data"]["user"]
        repos.extend(user["repositories"]["nodes"])
        page = user["repositories"]["pageInfo"]
        if not page["hasNextPage"]:
            break
        cursor = page["endCursor"]
    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    days = sorted((d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"])
    if len(days) < 365 or not repos:
        raise ValueError("Incomplete GitHub data")
    return repos, days[-365:]


def draw(repos, days):
    original = [r for r in repos if not r["isFork"]]
    languages = Counter(r["primaryLanguage"]["name"] for r in original if r["primaryLanguage"])
    counts = [n for _, n in days]
    stamp = date.fromisoformat(days[-1][0]).strftime("%d %b %Y")
    weekly = [sum(counts[i:i+7]) for i in range(len(counts)-84, len(counts), 7)]
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="300" viewBox="0 0 960 300">',
             '<title>Public GitHub activity through ' + stamp + '</title>',
             '<rect width="960" height="300" rx="20" fill="#091527"/>',
             '<g font-family="Arial, Helvetica, sans-serif">']

    def text(x, y, value, size=18, color="#a6bed6", weight=400, anchor="start"):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-weight="{weight}" '
                     f'font-size="{size}" fill="{color}">{escape(str(value))}</text>')

    def rect(x, y, w, h, color):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="{color}"/>')

    text(32, 35, "GITHUB   /   PUBLIC ACTIVITY", 16, "#4ce4db", 700)
    text(926, 35, stamp, 16, anchor="end")
    metrics = [(sum(counts), "Contributions · 365 days"),
               (sum(n > 0 for n in counts), "Active days · 365 days"),
               (len(repos), "Public repositories"),
               (sum(r["stargazerCount"] for r in original), "Stars · non-forks")]
    for x, (n, label) in zip([32, 290, 541, 771], metrics):
        text(x, 90, f"{n:,}", 42, "#f1f8ff", 700)
        text(x, 118, label)
    rect(32, 143, 895, 1, "#29415e")
    text(32, 178, "Weekly contributions · last 12 weeks", 19, "#f1f8ff", 700)
    for i, n in enumerate(weekly):
        h = max(3, round(60*n/max(1, max(weekly))))
        x = 33 + i*36
        rect(x, 273-h, 24, h, "#42dace" if n else "#29415e")
        text(x+12, 265-h, n, 15, anchor="middle")
    text(510, 178, "Top languages · non-fork repo count", 19, "#f1f8ff", 700)
    for i, (name, n) in enumerate(sorted(languages.items(), key=lambda p: (-p[1], p[0]))[:4]):
        x, y = 510 + (i % 2)*217, 221 + (i//2)*43
        rect(x, y-14, 12, 12, ["#ffda75", "#64b5ff", "#cfadff", "#4ce4db"][i])
        text(x+22, y, name, 19)
        text(x+188, y, n, 20, "#f1f8ff", 700, "end")
    return "\n".join(parts + ["</g></svg>"])


if __name__ == "__main__":
    svg = draw(*fetch(os.environ["GITHUB_REPOSITORY_OWNER"]))
    Path("dist").mkdir(exist_ok=True)
    Path("dist/activity.svg").write_text(svg, encoding="utf-8")
