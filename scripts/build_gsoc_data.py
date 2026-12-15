"""Build data/orgs.json and data/alumni.json from the public GSoC archive API."""

import json
import subprocess
import urllib.parse
from pathlib import Path

from curated_orgs import CURATED_ORGS, GSOC_YEARS

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
BASE = "https://summerofcode.withgoogle.com/api/archive/programs"


def fetch_json(url: str):
    out = subprocess.run(["curl", "-sS", "-m", "60", "-A", "oss-mentor/0.1", url], capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr.strip()[:300])
    return json.loads(out.stdout)


def main() -> None:
    DATA.mkdir(exist_ok=True)
    previous = {}
    orgs_path = DATA / "orgs.json"
    if orgs_path.exists():
        for o in json.loads(orgs_path.read_text()):
            previous[o["gsoc_slug"]] = o.get("github_stats")

    curated = {slug: (gh, bucket) for slug, gh, bucket in CURATED_ORGS}
    orgs_by_slug = {}
    alumni = []

    for year in GSOC_YEARS:
        orgs = fetch_json(f"{BASE}/{year}/organizations/")
        projects = fetch_json(f"{BASE}/{year}/projects/")
        for o in orgs:
            if o["slug"] in curated:
                rec = orgs_by_slug.setdefault(
                    o["slug"],
                    {
                        "name": o["name"],
                        "tagline": o.get("tagline", ""),
                        "website": o.get("website_url", ""),
                        "tech_tags": o.get("tech_tags", []),
                        "topic_tags": o.get("topic_tags", []),
                        "gsoc_years": [],
                        "projects_by_year": {},
                    },
                )
                rec["gsoc_years"].append(year)
                rec["tech_tags"] = sorted(set(rec["tech_tags"]) | set(o.get("tech_tags", [])))
                rec["topic_tags"] = sorted(set(rec["topic_tags"]) | set(o.get("topic_tags", [])))
        for p in projects:
            slug = p.get("organization_slug")
            if slug not in curated:
                continue
            github, bucket = curated[slug]
            rec = orgs_by_slug[slug]
            rec["projects_by_year"].setdefault(str(year), []).append(p["title"])
            name = p.get("contributor_display_name") or ""
            alumni.append(
                {
                    "name": name,
                    "year": year,
                    "org": p.get("organization_name", ""),
                    "gsoc_slug": slug,
                    "github_org": github,
                    "bucket": bucket,
                    "project": p.get("title", ""),
                    "tech_tags": p.get("tech_tags", []),
                    "topic_tags": p.get("topic_tags", []),
                    "project_url": p.get("project_code_url", ""),
                    "summary": p.get("abstract_short", ""),
                    "linkedin_search": "https://www.linkedin.com/search/results/people/?keywords="
                    + urllib.parse.quote_plus(f"{name} {p.get('organization_name', '')} GSoC"),
                    "github_search": "https://github.com/search?q="
                    + urllib.parse.quote_plus(name)
                    + "&type=users",
                }
            )

    orgs_out = []
    for slug, github, bucket in CURATED_ORGS:
        rec = orgs_by_slug.get(slug, {"name": slug, "tech_tags": [], "topic_tags": [], "gsoc_years": []})
        projects_by_year = rec.get("projects_by_year", {})
        latest = max((int(y) for y in projects_by_year), default=None)
        orgs_out.append(
            {
                "name": rec["name"],
                "gsoc_slug": slug,
                "github": github,
                "bucket": bucket,
                "tagline": rec.get("tagline", ""),
                "website": rec.get("website", ""),
                "tech_tags": rec.get("tech_tags", []),
                "topic_tags": rec.get("topic_tags", []),
                "gsoc_years": sorted(rec.get("gsoc_years", [])),
                "projects_latest_year": latest,
                "recent_projects": projects_by_year.get(str(latest), [])[:6] if latest else [],
                "alumni_recent": len([a for a in alumni if a["gsoc_slug"] == slug]),
                "github_stats": previous.get(slug),
            }
        )

    orgs_path.write_text(json.dumps(orgs_out, indent=2) + "\n")
    (DATA / "alumni.json").write_text(json.dumps(alumni, indent=2) + "\n")
    missing = [o["gsoc_slug"] for o in orgs_out if not o["gsoc_years"]]
    print(f"wrote {len(orgs_out)} orgs, {len(alumni)} alumni; no GSoC history: {missing}")


if __name__ == "__main__":
    main()
