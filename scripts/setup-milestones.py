"""Idempotent GitHub milestone setup. Requires gh auth with issues write."""
import json
import subprocess
import os

REPO = "phaletasss-max/hackathon-HSIL-hardvard-chan"
if os.environ.get("GITHUB_REPOSITORY", REPO) != REPO:
    raise SystemExit("Unexpected repository; refusing to change milestones.")

PHASES = [
    ("Fase 0 — Bases documentadas", "2026-12-31", [1]),
    ("Fase 1 — Dataset y validación", "2027-02-28", [2, 3, 4, 5]),
    ("Fase 2 — MVP", "2027-04-04", [6]),
    ("Fase 3 — Pitch y demo", "2027-04-15", [7]),
]

def api(path, *args):
    return json.loads(subprocess.check_output(["gh", "api", f"repos/{REPO}/{path}", *args], text=True))

def main():
    existing = api("milestones?state=all&per_page=100")
    for title, due, issues in PHASES:
        item = next((m for m in existing if m["title"] == title), None)
        if item is None:
            item = api("milestones", "-X", "POST", "-f", f"title={title}", "-f", f"due_on={due}T23:59:59Z")
        for issue in issues:
            current = api(f"issues/{issue}")
            if current["milestone"] is not None:
                if current["milestone"]["number"] != item["number"]:
                    raise SystemExit(f"Issue {issue} already has another milestone.")
            else:
                api(f"issues/{issue}", "-X", "PATCH", "-F", f"milestone={item['number']}")
            assert api(f"issues/{issue}")["milestone"]["number"] == item["number"]
        print(f"Verified milestone {item['number']}: {title}; issues {issues}")

if __name__ == "__main__":
    main()
