"""Enrich data/orgs.json with GitHub activity + open starter issues (uses the `gh` CLI)."""

import json
import subprocess
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ORGS = ROOT / "data" / "orgs.json"

GRAPHQL = """
query($login: String!) {
  organization(login: $login) {
    repositories(first: 100, orderBy: {field: PUSHED_AT, direction: DESC}) {
      totalCount
      nodes {
        name
        pushedAt
        stargazerCount
        isArchived
        primaryLanguage { name }
        issues(states: OPEN) { totalCount }
      }
    }
  }
}
"""


def gh(*args: str):
    out = subprocess.run(["gh", *args], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[:300])
    return json.loads(out.stdout) if out.stdout.strip() else None


def parse_dt(s: str | None):
    if not s:
        return None
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def fetch_stats(org: dict) -> dict:
    now = datetime.now(timezone.utc)
    login = org["github"]
    gql = gh("api", "graphql", "-f", f"query={GRAPHQL}", "-F", f"login={login}")
    repos = (gql.get("data", {}).get("organization") or {}).get("repositories", {})
    nodes = repos.get("nodes") or []
    active_30 = active_90 = 0
    last_push = None
    stars = 0
    open_issues = 0
    lang_counts: dict[str, int] = {}
    for r in nodes:
        if r.get("isArchived"):
            continue
        stars += r.get("stargazerCount") or 0
        open_issues += (r.get("issues") or {}).get("totalCount") or 0
        pushed = parse_dt(r.get("pushedAt"))
        if pushed:
            if last_push is None or pushed > last_push:
                last_push = pushed
            if pushed >= now - timedelta(days=30):
                active_30 += 1
            if pushed >= now - timedelta(days=90):
                active_90 += 1
                lang = (r.get("primaryLanguage") or {}).get("name")
                if lang:
                    lang_counts[lang] = lang_counts.get(lang, 0) + 1
    languages = [k for k, _ in sorted(lang_counts.items(), key=lambda kv: -kv[1])[:6]]

    gfi = gh(
        "api",
        "-X",
        "GET",
        "search/issues",
        "-f",
        f"q=org:{login} label:\"good first issue\" state:open",
        "-f",
        "per_page=50",
        "-f",
        "sort=created",
        "-f",
        "order=desc",
    )
    time.sleep(2.2)
    since = (now - timedelta(days=90)).strftime("%Y-%m-%d")
    merged = gh(
        "api",
        "-X",
        "GET",
        "search/issues",
        "-f",
        f"q=org:{login} is:pr is:merged merged:>={since}",
        "-f",
        "per_page=1",
    )
    time.sleep(2.2)

    issues = []
    for it in (gfi.get("items") or [])[:12]:
        if "pull_request" in it:
            continue
        repo = "/".join((it.get("repository_url") or "").split("/")[-2:])
        issues.append(
            {
                "title": it.get("title", ""),
                "url": it.get("html_url", ""),
                "repo": repo,
                "created_at": it.get("created_at", ""),
                "comments": it.get("comments", 0),
                "labels": [l.get("name", "") for l in it.get("labels", [])],
            }
        )

    return {
        "fetched_at": now.isoformat(),
        "public_repos": repos.get("totalCount", 0),
        "active_repos_30d": active_30,
        "active_repos_90d": active_90,
        "total_stars": stars,
        "open_issues": open_issues,
        "languages": languages,
        "last_push": last_push.isoformat() if last_push else None,
        "good_first_issues_open": gfi.get("total_count", 0),
        "merged_prs_90d": merged.get("total_count", 0),
        "starter_issues": issues,
    }


def main() -> None:
    orgs = json.loads(ORGS.read_text())
    for i, org in enumerate(orgs, 1):
        try:
            org["github_stats"] = fetch_stats(org)
            st = org["github_stats"]
            print(
                f"[{i}/{len(orgs)}] {org['github']}: gfi={st['good_first_issues_open']} "
                f"merged90={st['merged_prs_90d']} active30={st['active_repos_30d']}"
            )
        except Exception as e:  # noqa: BLE001
            print(f"[{i}/{len(orgs)}] {org['github']}: FAILED {e}")
    ORGS.write_text(json.dumps(orgs, indent=2) + "\n")
    print("updated", ORGS)


if __name__ == "__main__":
    main()
