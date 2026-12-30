"""Kontroller för beräkningar, urval, källor och publicerade tabeller."""
import csv
import json
import unittest
from collections import Counter
from urllib.parse import urlparse

from analys import ROOT, LIMIT, association, calculate, load, metrics, ranks, summarize


class CalculationTests(unittest.TestCase):
    def test_strict_limit(self):
        cases = [{"bok": [{"oms": LIMIT + d}]} for d in (-1, 0, 1)]
        self.assertEqual([x["status"] for x in calculate(cases)],
                         ["Högst 1,5 mkr", "Högst 1,5 mkr", "Ingår"])

    def test_financial_ratios(self):
        row = dict(period="2025-12", oms=100, ebit=20, avskr=5, lang=200,
                   kort=40, ranta=10, tillg=300, ek=60, resultat=4)
        b = metrics(row, dict(period="2024-12", ek=40))
        self.assertEqual([b[k] for k in ("ebitda", "marginal", "belaning", "oms_skuld",
                                         "skuld_ek", "ranta_skuld", "roe")],
                         [25, 0.25, 2, 0.5, 4, 0.05, 0.08])
        self.assertIsNone(metrics(row, dict(period="2023-12", ek=40))["roe"])

    def test_zero_and_unknown(self):
        row = metrics(dict(oms=10, ebit=1, lang=0, ranta=0, ek=-1, kort=12))
        self.assertEqual(row["belaning"], 0)
        for k in ("ebitda", "marginal", "roe", "skuld_ek", "oms_skuld", "ranta_skuld"):
            self.assertIsNone(row[k])
        self.assertEqual(metrics(dict(ebit=8, avskr=0))["ebitda"], 8)
        self.assertIsNone(metrics(dict(oms=0, lang=20))["belaning"])

    def test_spearman(self):
        self.assertEqual(ranks([4, 1, 1, 2]), [3, 0.5, 0.5, 2])
        rows = [dict(x=i, y=j) for i, j in [(0, 10), (0, 10), (1, 5), (7, 1), (10, None)]]
        a = association(rows, "x", "y")
        self.assertEqual(a["n"], 4)
        self.assertAlmostEqual(a["spearman"], -1)


class SnapshotTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.companies = calculate(load("bolag.json"))
        cls.stats = summarize(cls.companies)
        cls.included = [c for c in cls.companies if c["status"] == "Ingår"]

    def test_roster(self):
        screen = load("urval.json")
        self.assertEqual([r["rad"] for r in screen], list(range(1, 1378)))
        self.assertEqual([r["sida"] for r in screen], [1]*28 +
                         [p for p in range(2, 45) for _ in range(31)] + [45]*16)
        tested = [r["rad"] for r in screen if r["grupp"] == "Prövad"]
        self.assertEqual(sorted(i for c in self.companies for i in c["rader"]), tested)
        numbers = [c["org"] for c in self.companies if c["org"]]
        self.assertEqual(len(set(numbers)), len(numbers))
        for c in self.included:
            self.assertTrue(c["ort"])
            self.assertGreater(c["bok"][0]["oms"], LIMIT)
            self.assertFalse(c.get("osaker") or c.get("finans"))
            self.assertEqual(c["form"], "Aktiebolag")

    def test_periods_and_sources(self):
        for c in self.companies:
            periods = [b["period"] for b in c["bok"]]
            self.assertEqual(periods, sorted(set(periods), reverse=True))
            self.assertLessEqual(len(periods), 3)
            for b in c["bok"]:
                links = [b.get(k) for k in ("api", "tabell", "bf", "ratsit", "not")]
                links += b.get("ny", []) + b.get("originalrapport", [])
                self.assertTrue(any(links), c["org"])
                for url in filter(None, links):
                    self.assertTrue(urlparse(url).hostname and url.startswith("https://"), url)

    def test_balance(self):
        for c in self.included:
            for b in c["bok"]:
                if any(b.get(k) is None for k in ("tillg", "ek", "lang", "kort")):
                    continue
                total = sum(b.get(k, 0) for k in ("ek", "lang", "kort", "avsatt", "reserver"))
                tol = 100_000 if b.get("ratsit") or "avrundade" in b.get("kommentar", "") else 3_000
                self.assertLessEqual(abs(total - b["tillg"]), tol, (c["org"], b["period"]))

    def test_summary_and_dashboard(self):
        self.assertEqual(self.stats, load("sammanfattning.json"))
        html = (ROOT / "rapport.html").read_text(encoding="utf-8")
        payload = html.split("const data=", 1)[1].split(";\n", 1)[0]
        self.assertEqual(json.loads(payload)["companies"], self.companies)
        self.assertEqual(sum(r["n"] for r in self.stats["grupper"]), self.stats["samband"]["senaste"]["n"])
        self.assertEqual(self.stats["marginal_samma_bolag"]["n"], self.stats["roe_samma_bolag"]["n"])

    def test_csv_exports(self):
        def read(name):
            with (ROOT / "data" / name).open(encoding="utf-8-sig", newline="") as stream:
                return list(csv.DictReader(stream, delimiter=";"))

        register = read("register.csv")
        self.assertEqual(Counter(r["Status"] for r in register), self.stats["urval"])
        annual = read("bokslut.csv")
        expected = {(c["org"], b["period"]): b for c in self.included for b in c["bok"]}
        self.assertEqual(len(annual), len(expected))
        for r in annual:
            b = expected.pop((r["Org.nr"], r["Bokslut"]))
            self.assertEqual(int(r["Omsättning (kr)"]), b["oms"])
            for field, key in [("EBITDA (kr)", "ebitda"), ("Långfristiga skulder (kr)", "lang"),
                               ("Räntekostnad (kr)", "ranta")]:
                self.assertEqual(r[field], str(b[key]) if b.get(key) is not None else "")


if __name__ == "__main__":
    unittest.main()
