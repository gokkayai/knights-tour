from pathlib import Path
import re


def test_local_guide_links():
    for source in [Path("README.md"), *Path("docs").glob("*.md")]:
        for link in re.findall(r"\]\(([^)]+)\)", source.read_text()):
            if not link.startswith(("http", "#")):
                assert (source.parent / link.split("#")[0]).exists(), (source, link)
