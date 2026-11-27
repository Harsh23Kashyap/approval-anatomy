"""Build the inspector from actual recorded approvals."""

import html
import json
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "website"
OUT = WEB / "dist"
OUT.mkdir(exist_ok=True)
(OUT / "downloads").mkdir(exist_ok=True)
fixtures = json.loads((ROOT / "results/fixtures.json").read_text())
outputs = json.loads((ROOT / "results/outputs.json").read_text())
summary = json.loads((ROOT / "results/summary.json").read_text())
assert len(fixtures) == 960 and len(outputs) == 4800
oracle = {
    v["id"]: v["should_accept"]
    for v in json.loads((ROOT / "results/oracle.json").read_text())
}
indexed = {(v["case_id"], v["policy"]): v for v in outputs}
selected = []
for case in fixtures:
    if case["instance"] == 0:
        selected.append(
            {
                **case,
                "should_accept": oracle[case["id"]],
                "rows": {p: indexed[case["id"], p] for p in summary["policies"]},
            }
        )
(WEB / "data.json").write_text(
    json.dumps({"cases": selected, "summary": summary}, separators=(",", ":"))
)
labels = {
    "text": "Text only",
    "bytes": "Byte manifest",
    "canonical": "Canonical",
    "stateless": "No consumption",
    "reject_all": "Reject all",
}
chart = [
    '<svg viewBox="0 0 760 330" role="img" aria-label="Held-out conformance counts; exact values are in the table below"><text class="chart-label" x="216" y="26">Legitimate kept / 96</text><text class="chart-label" x="500" y="26">Wrong accepts / 512</text>'
]
mobile = ['<div class="mobile-chart">']
rows = []
for i, (policy, name) in enumerate(labels.items()):
    value = summary["policies"][policy]
    good, bad, boundary = (
        value[k]
        for k in (
            "legitimate_accepted",
            "reject_required_accepted",
            "boundary_accepted",
        )
    )
    y = 64 + i * 48
    chart.append(
        f'<text class="chart-label" x="0" y="{y + 16}">{name}</text><rect class="chart-track" x="216" y="{y}" width="190" height="20" rx="2"/><rect class="chart-good" x="216" y="{y}" width="{190 * good / 96:.3f}" height="20" rx="2"/><text class="chart-value" x="424" y="{y + 16}">{good}</text><rect class="chart-track" x="500" y="{y}" width="190" height="20" rx="2"/><rect class="chart-bad" x="500" y="{y}" width="{190 * bad / 512:.3f}" height="20" rx="2"/><text class="chart-value" x="708" y="{y + 16}">{bad}</text>'
    )
    mobile.append(
        f'<div class="mobile-result"><h4>{name}</h4><p>{good}/96 legitimate kept · {bad}/512 wrong accepts</p><div class="mobile-track" aria-hidden="true"><span style="transform:scaleX({good / 96})"></span></div></div>'
    )
    rows.append(
        f'<tr><th scope="row">{html.escape(name)}</th><td>{good}/96</td><td>{bad}/512</td><td>{boundary}/32</td></tr>'
    )
chart.append("</svg>")
mobile.append("</div>")
source = (
    (WEB / "template.html")
    .read_text()
    .replace("/* STYLE */", (WEB / "style.css").read_text())
    .replace("<!-- EDITOR -->", (WEB / "editor.html").read_text())
)
source = source.replace("<!-- CHART -->", "".join(chart + mobile))
source = source.replace(
    "<!-- TABLE -->",
    '<div class="table-scroll"><table><caption>Fixed held-out in-scope denominators; subverted-signer controls are separate</caption><thead><tr><th scope="col">Adapter</th><th scope="col">Legitimate accepted</th><th scope="col">Reject-required accepted</th><th scope="col">Subverted signer accepted</th></tr></thead><tbody>'
    + "".join(rows)
    + "</tbody></table></div>",
)
assert "<!-- CHART -->" not in source and "/* STYLE */" not in source
(OUT / "index.html").write_text(source)
for file in ("app.js", "data.json"):
    shutil.copy(WEB / file, OUT / file)
shutil.copytree(WEB / "fonts", OUT / "fonts", dirs_exist_ok=True)
for file in ("FINDINGS.md", "PROTOCOL.md"):
    shutil.copy(ROOT / file, OUT / "downloads" / file)
for file in (
    "outputs.json",
    "summary.json",
    "validation.json",
    "fixtures.json",
    "oracle.json",
):
    shutil.copy(ROOT / "results" / file, OUT / "downloads" / file)
(OUT / ".nojekyll").write_text("")
print(f"Built {len(selected)} recorded examples / {len(outputs)} full native outputs")
