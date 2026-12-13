import csv
from pathlib import Path
import re


def test_local_guide_links():
    for source in [Path("README.md"), *Path("docs").glob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", source.read_text()):
            if not link.startswith(("http", "#")):
                assert (source.parent / link.split("#")[0]).exists(), (source, link)


def test_readme_ranking_matches_archived_success_rates():
    with Path("results/overall.csv").open() as source:
        rows = sorted(csv.DictReader(source), key=lambda r: float(r["success"]), reverse=True)
    readme = Path("README.md").read_text().replace("**", "")
    ranking = re.findall(r"\(`(\w+)`\) \| (\d+) \| ([\d.]+%) \|", readme)
    assert ranking == [(r["algorithm"], r["solved"], f'{float(r["success"]):.1%}') for r in rows]
    leader, second = rows[:2]
    gap = int(leader["solved"]) - int(second["solved"])
    points = 100 * gap / int(leader["attempts"])
    assert f"{gap} more starts (+{points:.1f} percentage points)" in readme
