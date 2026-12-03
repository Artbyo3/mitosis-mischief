import html
import json
import os
import sys
from datetime import datetime, timezone

TOTAL_COMPOUNDS = 379

CSS = """:root{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;background:#0d1117;color:#e6edf3;line-height:1.55}
header{border-bottom:1px solid #26313d;padding:14px 20px;display:flex;gap:26px;align-items:baseline;flex-wrap:wrap}
.brand{font-weight:700;font-size:18px;color:#e6edf3;text-decoration:none}
.brand span{color:#58c98a}
nav a{color:#9fb3c8;text-decoration:none;margin-right:18px;font-size:15px}
nav a:hover{color:#e6edf3}
main{max-width:960px;margin:0 auto;padding:28px 20px 40px}
h1{font-size:26px;margin:0 0 10px}
h2{font-size:19px;margin:28px 0 8px}
p{color:#c3d0dd}
.card{border:1px solid #26313d;border-radius:10px;padding:16px 18px;margin:18px 0;background:#11161d}
.big{font-size:30px;font-weight:700;color:#58c98a}
table{width:100%;border-collapse:collapse;font-size:14px;margin-top:12px}
th,td{border-bottom:1px solid #26313d;padding:7px 8px;text-align:left;vertical-align:top}
th{color:#9fb3c8;font-weight:600}
.up{color:#7ee0a3}
.down{color:#ff9d8a}
input{width:100%;padding:10px 12px;border-radius:8px;border:1px solid #26313d;background:#11161d;color:#e6edf3;font-size:15px}
footer{border-top:1px solid #26313d;padding:14px 20px;color:#7d8ea1;font-size:13px}
a{color:#58c98a}
.small{font-size:13px;color:#7d8ea1}
"""

NAV = """<header><a class="brand" href="index.html">Mitosis <span>Mischief</span></a><nav><a href="index.html">Home</a><a href="results.html">Results</a><a href="method.html">Method</a></nav></header>"""

FOOT = """<footer>In silico predictions from a research model. Hypotheses, not medical findings or advice. Code and site: AGPL-3.0.</footer>"""


def page(title, body):
    return ("<!DOCTYPE html>\n<html lang=\"en\">\n<head>\n<meta charset=\"utf-8\">\n"
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\">\n"
            "<title>" + title + " - Mitosis Mischief</title>\n"
            "<link rel=\"stylesheet\" href=\"style.css\">\n</head>\n<body>\n"
            + NAV + "\n<main>\n" + body + "\n</main>\n" + FOOT + "\n</body>\n</html>\n")


def esc(value):
    if value is None:
        return "-"
    return html.escape(str(value))


def first_with(ranked, sign):
    for token in ranked:
        if token.startswith(sign):
            return token[1:]
    return "-"


def load_results(mirror):
    records = []
    for name in sorted(os.listdir(mirror)):
        if name.endswith(".json"):
            path = os.path.join(mirror, name)
            with open(path) as handle:
                record = json.load(handle)
            record["_mtime"] = os.path.getmtime(path)
            records.append(record)
    return records


def result_row(record):
    ranked = record["ranked_residual_genes"]
    return ("<tr><td>" + esc(record["drug"]) + "</td><td>" + esc(record.get("moa_fine")) +
            "</td><td>" + esc(record.get("targets")) + "</td><td class=\"up\">" +
            str(record["n_up"]) + "</td><td class=\"down\">" + str(record["n_down"]) +
            "</td><td class=\"up\">" + esc(first_with(ranked, "+")) +
            "</td><td class=\"down\">" + esc(first_with(ranked, "-")) + "</td></tr>")


def results_table(records):
    rows = "\n".join(result_row(r) for r in sorted(records, key=lambda r: r["drug"].lower()))
    return ("<table id=\"t\"><thead><tr><th>Drug</th><th>Mechanism</th><th>Target</th>"
            "<th>Genes up</th><th>Genes down</th><th>Top up</th><th>Top down</th></tr></thead>"
            "<tbody>\n" + rows + "\n</tbody></table>")


def index_body(records, stamp):
    latest = sorted(records, key=lambda r: r["_mtime"], reverse=True)[:5]
    rows = "\n".join(result_row(r) for r in latest)
    return ("<h1>A virtual drug screen against lung cancer cells</h1>"
            "<p>Mitosis Mischief runs CellGemma, a Google DeepMind model that predicts how a human cell's genes respond to a drug, "
            "against A549 lung cancer cells. Every compound in the Tahoe-100M library is screened in silico on a private server, "
            "around the clock. Each result is a predicted gene-response fingerprint: a hypothesis a real lab could test, not a medical finding.</p>"
            "<div class=\"card\"><div class=\"big\">" + str(len(records)) + " / " + str(TOTAL_COMPOUNDS) + "</div>"
            "<p>compounds screened so far. Updated " + stamp + ".</p></div>"
            "<h2>Latest results</h2>"
            "<table><thead><tr><th>Drug</th><th>Mechanism</th><th>Target</th><th>Genes up</th><th>Genes down</th><th>Top up</th><th>Top down</th></tr></thead><tbody>\n"
            + rows + "\n</tbody></table>"
            "<p><a href=\"results.html\">See all results</a> &middot; <a href=\"method.html\">How it works</a></p>")


def results_body(records):
    return ("<h1>Screen results</h1>"
            "<p>Predicted residual gene responses in A549 lung cancer cells at 0.5 uM. "
            "Counts are genes the model ranks as changed beyond the dataset-wide average response.</p>"
            "<input id=\"q\" type=\"search\" placeholder=\"Search drug, mechanism, target, gene...\">"
            + results_table(records) +
            "<script>\nconst q = document.getElementById('q');\n"
            "const rows = document.querySelectorAll('#t tbody tr');\n"
            "q.addEventListener('input', () => {\n"
            "const v = q.value.toLowerCase();\n"
            "rows.forEach(r => { r.style.display = r.textContent.toLowerCase().includes(v) ? '' : 'none'; });\n"
            "});\n</script>")


def method_body():
    return ("<h1>Method</h1>"
            "<h2>The model</h2>"
            "<p>CellGemma (Google DeepMind, built on Gemma 4 E4B, Apache 2.0) predicts the residual gene response of a single cell "
            "to a perturbation, relative to a dataset-wide mean-shift baseline. A dataset-specific expression decoder (stage 2) "
            "can then convert the ranked gene list into continuous expression changes.</p>"
            "<h2>The screen</h2>"
            "<p>Compounds: the 379-drug Tahoe-100M metadata library (names, targets, mechanisms, chemical structures). "
            "Context: A549 lung cancer cells, control expression from the model's published control sample. "
            "Conditions: 0.5 uM, temperature 0.7, seed 42, served locally as a Q6_K GGUF through llama.cpp. "
            "Human-approved drugs are screened first.</p>"
            "<h2>Validation gate</h2>"
            "<p>Before the screen ran, the local build had to reproduce two published example tasks and match the model run in "
            "Google's own software stack on the original weights, gene sign by gene sign. Panobinostat: 148 of 148 shared genes agreed. "
            "MYC knockdown in K562: 126 of 126 agreed. Only then did unattended screening start.</p>"
            "<h2>Limits</h2>"
            "<p>These are computational predictions from one model, in one cell line, at one dose. They rank hypotheses for "
            "laboratory follow-up. They are not measurements, not evidence of clinical effect, and not medical advice.</p>"
            "<p class=\"small\">Primary sources: the CellGemma model card (Hugging Face, google/cellgemma-e4b) and the Tahoe-100M dataset (tahoebio/Tahoe-100M).</p>")


def main():
    mirror = sys.argv[1]
    outdir = sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    records = load_results(mirror)
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    outputs = {
        "index.html": page("Home", index_body(records, stamp)),
        "results.html": page("Results", results_body(records)),
        "method.html": page("Method", method_body()),
        "style.css": CSS,
    }
    for name, content in outputs.items():
        with open(os.path.join(outdir, name), "w") as handle:
            handle.write(content)
    print("wrote", len(outputs), "files for", len(records), "results")


if __name__ == "__main__":
    main()
