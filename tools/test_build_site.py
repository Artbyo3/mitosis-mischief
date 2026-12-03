import json
import os
import re
import tempfile
import unittest

from tools import build_site


def write_json(directory, filename, payload, mtime=None):
    path = os.path.join(directory, filename)
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(payload, handle)
    if mtime is not None:
        os.utime(path, (mtime, mtime))
    return path


def read_text(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class TestBuildSite(unittest.TestCase):
    def test_empty_mirror(self):
        with tempfile.TemporaryDirectory() as tmp:
            mirror = os.path.join(tmp, "mirror")
            outdir = os.path.join(tmp, "docs")
            os.makedirs(mirror)
            file_count, record_count = build_site.build_site(
                mirror,
                outdir,
                stamp="2026-12-03 15:49 UTC",
            )
            self.assertEqual(file_count, 4)
            self.assertEqual(record_count, 0)
            index_html = read_text(os.path.join(outdir, "index.html"))
            self.assertIn("0 <span class=\"metric-denom\">/ 379</span>", index_html)
            self.assertIn("No screened compounds have been published yet.", index_html)

    def test_three_compounds_and_hygiene(self):
        with tempfile.TemporaryDirectory() as tmp:
            mirror = os.path.join(tmp, "mirror")
            outdir = os.path.join(tmp, "docs")
            os.makedirs(mirror)
            write_json(
                mirror,
                "panobinostat.json",
                {
                    "drug": "Panobinostat",
                    "moa_fine": "HDAC inhibitor",
                    "targets": "HDAC1, HDAC2, HDAC3, HDAC6, HDAC8, HDAC10, HDAC11",
                    "n_up": 1016,
                    "n_down": 1015,
                    "ranked_residual_genes": ["+HSP90AA1", "-SERPINE1", "+CDKN1A", "-MYC"],
                },
                mtime=1000.0,
            )
            write_json(
                mirror,
                "5-azacytidine.json",
                {
                    "drug": "5-Azacytidine",
                    "moa_fine": "DNA methyltransferase inhibitor",
                    "targets": "DNMT1",
                    "n_up": 312,
                    "n_down": 121,
                    "ranked_residual_genes": ["+PPP1R15A", "-MT-ND1"],
                },
                mtime=2000.0,
            )
            write_json(
                mirror,
                "5-fluorouracil.json",
                {
                    "drug": "5-Fluorouracil",
                    "moa_fine": "DNA synthesis/repair inhibitor",
                    "targets": "TYMS",
                    "n_up": 206,
                    "n_down": 115,
                    "ranked_residual_genes": ["+MT2A", "-FTH1"],
                },
                mtime=3000.0,
            )

            build_site.main([mirror, outdir, "--timestamp", "2026-12-03 15:49 UTC"])

            index_html = read_text(os.path.join(outdir, "index.html"))
            results_html = read_text(os.path.join(outdir, "results.html"))
            method_html = read_text(os.path.join(outdir, "method.html"))
            style_css = read_text(os.path.join(outdir, "style.css"))

            self.assertIn("3 <span class=\"metric-denom\">/ 379</span>", index_html)
            self.assertIn("0.8%", index_html)
            self.assertIn("433", index_html)
            self.assertIn("Panobinostat", index_html)

            tbody_match = re.search(r"<tbody>(.*?)</tbody>", index_html, re.DOTALL)
            self.assertIsNotNone(tbody_match)
            latest_tbody = tbody_match.group(1)
            self.assertLess(latest_tbody.index("5-Fluorouracil"), latest_tbody.index("5-Azacytidine"))
            self.assertLess(latest_tbody.index("5-Azacytidine"), latest_tbody.index("Panobinostat"))

            self.assertIn("+4</span>", results_html)
            self.assertIn("HDAC11", results_html)
            data_match = re.search(
                r"<script id=\"screen-data\" type=\"application/json\">(.*?)</script>",
                results_html,
                re.DOTALL,
            )
            self.assertIsNotNone(data_match)
            details = json.loads(data_match.group(1))
            self.assertEqual(details["detail-2"]["u"], ["HSP90AA1", "CDKN1A"])
            self.assertEqual(details["detail-2"]["d"], ["SERPINE1", "MYC"])

            self.assertIn("href=\"index.html\" aria-current=\"page\"", index_html)
            self.assertIn("href=\"results.html\" aria-current=\"page\"", results_html)
            self.assertIn("href=\"method.html\" aria-current=\"page\"", method_html)

            self.assertNotIn("/*", style_css)
            allowed_urls = {
                "https://huggingface.co/google/cellgemma-e4b",
                "https://huggingface.co/datasets/tahoebio/Tahoe-100M",
            }
            for page_html in (index_html, results_html, method_html):
                self.assertNotIn("<!--", page_html)
                self.assertNotIn("<form", page_html.lower())
                found_urls = set(re.findall(r"https?://[^\s\"'<>]+", page_html))
                self.assertTrue(found_urls.issubset(allowed_urls), f"Unexpected URLs: {found_urls}")

            script_match = re.search(r"<script>\n(.*?)</script>", results_html, re.DOTALL)
            self.assertIsNotNone(script_match)
            script_text = script_match.group(1)
            self.assertNotIn("/*", script_text)
            self.assertIsNone(re.search(r"(^|\s)//", script_text, re.MULTILINE))

    def test_escaping_and_optional_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            mirror = os.path.join(tmp, "mirror")
            outdir = os.path.join(tmp, "docs")
            os.makedirs(mirror)
            write_json(
                mirror,
                "edge.json",
                {
                    "drug": "Drug </script><script>alert(1)</script>",
                    "moa_fine": None,
                    "targets": None,
                    "n_up": 5,
                    "n_down": 0,
                    "ranked_residual_genes": ["+TP53</script>"],
                },
                mtime=100.0,
            )
            build_site.build_site(mirror, outdir, stamp="2026-12-03 15:49 UTC")
            results_html = read_text(os.path.join(outdir, "results.html"))
            self.assertNotIn("<script>alert(1)</script>", results_html)
            self.assertIn("&lt;/script&gt;&lt;script&gt;alert(1)&lt;/script&gt;", results_html)
            self.assertNotIn("TP53</script>", results_html)

    def test_scalability_420_compounds(self):
        with tempfile.TemporaryDirectory() as tmp:
            mirror = os.path.join(tmp, "mirror")
            outdir = os.path.join(tmp, "docs")
            os.makedirs(mirror)
            ranked = [f"+UPGENE{i}" for i in range(100)] + [f"-DNGENE{i}" for i in range(100)]
            for idx in range(420):
                write_json(
                    mirror,
                    f"compound_{idx:04d}.json",
                    {
                        "drug": f"Compound-{idx:04d}",
                        "moa_fine": f"Class {idx % 12}",
                        "targets": "TGT1, TGT2, TGT3, TGT4, TGT5",
                        "n_up": 100 + idx,
                        "n_down": 50 + (idx % 40),
                        "ranked_residual_genes": ranked,
                    },
                    mtime=1000.0 + idx,
                )
            file_count, record_count = build_site.build_site(
                mirror,
                outdir,
                total_compounds=420,
                stamp="2026-12-03 15:49 UTC",
            )
            self.assertEqual(file_count, 4)
            self.assertEqual(record_count, 420)
            results_path = os.path.join(outdir, "results.html")
            results_size = os.path.getsize(results_path)
            self.assertLess(results_size, 1_000_000)
            results_html = read_text(results_path)
            self.assertIn("Class 0 (35)", results_html)
            data_match = re.search(
                r"<script id=\"screen-data\" type=\"application/json\">(.*?)</script>",
                results_html,
                re.DOTALL,
            )
            self.assertIsNotNone(data_match)
            details = json.loads(data_match.group(1))
            self.assertEqual(len(details["detail-0"]["u"]), build_site.MAX_DETAIL_GENES)
            self.assertIn("UPGENE29", details["detail-0"]["x"])
            self.assertNotIn("UPGENE30", details["detail-0"]["x"])


if __name__ == "__main__":
    unittest.main()
