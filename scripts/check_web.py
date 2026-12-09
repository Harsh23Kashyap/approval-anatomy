"""Check that the built inspector exports actual saved rows and valid links."""

from html.parser import HTMLParser
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1]
subprocess.run(["python3", str(ROOT / "website/build.py")], check=True)
web = ROOT / "website/dist"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if "id" in values:
            self.ids.append(values["id"])
        if tag in ("a", "script", "link"):
            value = values.get("href") or values.get("src")
            if value:
                self.links.append(value)


page = Page()
source = (web / "index.html").read_text()
page.feed(source)
assert len(page.ids) == len(set(page.ids)), "Duplicate rendered IDs"
for link in page.links:
    if link.startswith(("https://", "http://", "data:", "javascript:")):
        continue
    if link.startswith("#"):
        assert not link[1:] or link[1:] in page.ids, link
    else:
        assert (web / link).is_file(), link
assert '<style id="ui-page-styles">' in source
editor = (ROOT / "website/editor.html").read_text()
assert "querySelector('head style')" not in editor
assert 'getElementById("ui-page-styles")' in editor
assert "independent" in source.lower()
subset = json.loads((web / "data.json").read_text())
raw = json.loads((ROOT / "results/outputs.json").read_text())
indexed = {(r["case_id"], r["policy"]): r for r in raw}
assert len(subset["cases"]) == 120
for case in subset["cases"]:
    assert case["instance"] == 0
    for policy, row in case["rows"].items():
        assert row == indexed[case["id"], policy]
assert subset["summary"] == json.loads((ROOT / "results/summary.json").read_text())
for name in ("FINDINGS.md", "PROTOCOL.md"):
    assert (web / "downloads" / name).read_bytes() == (ROOT / name).read_bytes()
for name in (
    "outputs.json",
    "summary.json",
    "validation.json",
    "fixtures.json",
    "oracle.json",
):
    assert (web / "downloads" / name).read_bytes() == (
        ROOT / "results" / name
    ).read_bytes()
subprocess.run(["node", "--check", str(ROOT / "website/app.js")], check=True)
print(
    "Built 120 real cases / 600 matching native rows; local links, IDs, provenance and downloads verified"
)
