"""Self-contained inspection report for the training-only pilot."""

from html import escape

from .cardcheck import pair_issues
from .community import LANGS, key, read, save, stage_time
from .spelling import check_all


def decision(row, accepted):
    if not row["draft"]:
        return "Invalid draft"
    if "target" not in row:
        return "Duplicate draft"
    if row["uid"] in accepted:
        return "Accepted"
    if not row["complete"]:
        return "Incomplete"
    if row["status"] != "rewritten":
        return row["status"].capitalize()
    if key(row["target"]) == key(row["draft"]):
        return "Copy"
    report = check_all(row["draft"], row["target"], row["language"])
    reasons = [f.kind for f in report.findings] + pair_issues(row)
    return ", ".join(reasons) or "Duplicate target"


def review(run, drafts, targets, selected, filter_seconds):
    by_id = {r["uid"]: r for r in targets}
    accepted = {r["uid"] for r in selected}
    languages = {}
    for lang in LANGS:
        ids = {r["uid"] for r in drafts if r["language"] == lang}
        languages[lang] = {
            "planned": len(ids),
            "valid": len(ids & by_id.keys()),
            "accepted": len(ids & accepted),
        }

    path = run / "sample.json"
    seconds = {
        "drafts": stage_time(run, "drafts", drafts),
        "targets": stage_time(run, "targets", targets),
        "filter": read(path)["seconds"]["filter"] if path.exists() else filter_seconds,
    }
    data = {
        "cards": sorted({r["id"] for r in drafts}),
        "seconds": seconds,
        "languages": languages,
        "decisions": {},
    }
    parts = [
        """<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Aucternis | Training sample</title>
<style>
body{max-width:1120px;margin:3em auto;padding:0 4%;background:#f5f2e9;color:#11131a;
font:16px/1.5 system-ui;overflow-wrap:anywhere}
article{break-inside:avoid;border-top:1px solid #7775d9;padding:1em 0}
section{display:grid;grid-template-columns:1fr 1fr;gap:2em}
div{white-space:pre-wrap;font:18px/1.55 Georgia,serif}
b{display:block;color:#514fa6;font:600 14px system-ui;margin-bottom:.5em}
@media(max-width:700px){section{grid-template-columns:1fr;gap:1em}}
</style><h1>Training sample</h1>
<p>Compare the facts with both texts. Check who did what, quantities, attribution,
certainty and language. Accepted pairs still need human review.</p>"""
    ]
    for lang, counts in languages.items():
        parts.append(
            f"<p><strong>{lang}</strong> · {counts['planned']} planned · "
            f"{counts['valid']} valid drafts · {counts['accepted']} accepted</p>"
        )
    parts.append("<p>" + " · ".join(f"{k} {v:.2f} s" for k, v in seconds.items()) + "</p>")
    for draft in drafts:
        row = by_id.get(draft["uid"], draft)
        status = decision(row, accepted)
        data["decisions"][row["uid"]] = status
        parts.append(
            f"<article><h2>#{row['id']} · {row['language']} · {escape(row['genre'])}"
            f" · {escape(status)}</h2><p>{escape(row['facts'])}</p><section>"
        )
        for label, field in (("Draft", "draft"), ("Open output", "target")):
            text = row.get(field, "")
            parts.append(
                f"<div><b>{label} · {len(text.split())} words</b>{escape(text) or '—'}</div>"
            )
        parts.append("</section>")
        for field in ("attempts", "candidates"):
            if row.get(field):
                parts.append(f"<details><summary>{field.title()}</summary>")
                for attempt in row[field]:
                    reason = ", ".join(attempt["reasons"]) or "Passed"
                    parts.append(f"<p>{attempt['seed']} · {escape(reason)}</p>")
                parts.append("</details>")
        parts.append("</article>")
    save(path, data)
    tmp = run / "sample.html.tmp"
    tmp.write_text("\n".join(parts + ["</html>"]), encoding="utf8")
    tmp.replace(run / "sample.html")
    print(languages, seconds, run / "sample.html")
