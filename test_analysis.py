"""Cross-check the published results. Run after building the report."""
import unittest

import numpy as np
import pandas as pd
from pypdf import PdfReader
from scipy import stats

import analysis as a
from figures import PANELS


class AnalysisTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.clean = pd.read_csv(a.OUT / "company_years.csv", dtype={"cluster": str})
        cls.fits = pd.read_csv(a.OUT / "regressions.csv")
        cls.firms = pd.read_csv(a.OUT / "company_means.csv")

    def test_register(self):
        roster, companies, accounts = [a.read(n+".csv") for n in ("roster", "companies", "accounts")]
        self.assertEqual(len(roster), 1377)
        self.assertEqual(roster.row.nunique(), len(roster))
        self.assertEqual(roster.id.count(), 724)
        self.assertEqual(set(roster.id.dropna()), set(companies.id))
        self.assertEqual(len(companies), 716)
        self.assertTrue(companies.id.is_unique)
        self.assertTrue(set(accounts.id) <= set(companies.id))
        self.assertTrue(accounts.sources.str.startswith("https://").all())
        self.assertFalse(accounts.duplicated(["id", "period"]).any())
        self.assertLessEqual(accounts.id.value_counts().max(), 3)

    def test_screen(self):
        pool, flow = a.screening(a.prepare())
        self.assertEqual((len(pool), pool.id.nunique()), (1670, 558))
        self.assertEqual(set(zip(pool.id[pool.kept], pool.period[pool.kept])),
                         set(zip(self.clean.id, self.clean.period)))
        self.assertTrue(pool.all_reasons.ne("").equals(~pool.kept))
        for label in a.SAMPLES:
            s = a.sample(pool, label)
            f = flow[flow["sample"].eq(label)]
            np.testing.assert_array_equal(len(s) - f.removed.cumsum(), f.remaining)
            self.assertEqual(f.remaining.iloc[-1], s.kept.sum())
            self.assertEqual(f.companies.iloc[-1], s[s.kept].id.nunique())
        self.assertFalse(self.clean.duplicated(["org_number", "year"]).any())
        self.assertEqual((len(self.clean), self.clean.id.nunique(), len(a.sample(self.clean, "2025"))),
                         (402, 195, 132))

    def test_amounts(self):
        d = self.clean
        for cond in [d.months.eq(12), d.industry_sni.eq(68201), d.revenue.gt(1_500_000),
                     d.debt_sales.between(1,18), d.ebitda_margin.between(10,85),
                     d.rate.between(.5,10), d.short_share.le(.4), d.book_assets.ge(.5),
                     d.book_sales.between(1,35), d.postal_town.notna()]:
            self.assertTrue(cond.all())
        balances = d.book_equity + d.debt + d.short_liabilities + d.provisions.fillna(0) + d.reserves.fillna(0)
        np.testing.assert_allclose(d.assets, balances, atol=2000, rtol=0)
        np.testing.assert_allclose(d.ebitda, d.ebit + d.depreciation)
        np.testing.assert_allclose(d.rate, 100*d.interest/d.debt)
        np.testing.assert_allclose(d.debt_sales, d.debt/d.revenue)
        np.testing.assert_allclose(d.margin, 100*(d.ebitda-d.interest)/d.revenue)
        np.testing.assert_allclose(d.property_return, 100*d.surplus/(d.value-d.debt))
        np.testing.assert_allclose(d.ltv, 100*d.debt/d.value)
        self.assertTrue((d.property_equity > 0).all())
        self.assertEqual(d.property_book.notna().sum(), 102)

    def test_ceiling(self):
        all_values = pd.read_csv(a.OUT / "valuations.csv")
        d = self.clean
        self.assertEqual(len(all_values), len(a.VALUATIONS)*len(d))
        self.assertFalse(all_values.duplicated(["id", "period", "method"]).any())
        for method in a.VALUATIONS:
            v = all_values[all_values.method.eq(method)]
            np.testing.assert_allclose(v.value, np.maximum(v.start_value, d.debt.to_numpy()/.75))
            np.testing.assert_allclose(v.ltv, 100*d.debt.to_numpy()/v.value)
            self.assertTrue((v.ltv <= 75).all())
            self.assertTrue((v.property_equity > 0).all())
            self.assertTrue((v.ltv[v.floor_used] == 75).all())
        test = pd.DataFrame(dict(book_base=[1e6], debt=[60e6], surplus=[-1e6], revenue=[2e6]))
        for method in a.VALUATIONS:
            v = a.value(test, method).iloc[0]
            self.assertTrue(v.floor_used)
            self.assertEqual((v.value, v.ltv, v.property_return), (80e6,75,-5))

    def test_multipliers(self):
        p = a.read("valuation_peers.csv")
        b = np.nanmedian(p.market_msek / p.cost_book_msek)
        r = np.median(p.market_msek / p.rent_msek)
        self.assertAlmostEqual(b, 2.49444226506, places=6)
        self.assertAlmostEqual(r, 19.4636081, places=6)
        d = self.clean
        np.testing.assert_allclose(d.start_value, np.sqrt(d.book_base*b*d.revenue*r))
        self.assertFalse(d.floor_used.any())
        check = a.peer_check()
        self.assertEqual(len(check), 12)
        self.assertTrue(check[check.method.eq("Blend")].error_pct.abs().between(5,12).all())

    def test_regressions(self):
        # Independent check using SciPy and a hand-computed cluster sandwich.
        self.assertEqual(len(self.fits), len(a.MODELS)*2)
        for row in self.fits.itertuples():
            d = a.sample(self.clean, row.sample).dropna(subset=[row.x, row.y])
            x, y = d[row.x], d[row.y]
            fit = stats.linregress(x,y)
            n, g = len(d), d.cluster.nunique()
            self.assertEqual((row.n, row.companies, row.groups), (n, d.id.nunique(), g))
            residual = y - fit.intercept - fit.slope*x
            scores = ((x-x.mean())*residual).groupby(d.cluster).sum()
            correction = g/(g-1)*(n-1)/(n-2)
            se = np.sqrt(correction * (scores**2).sum()) / ((x-x.mean())**2).sum()
            p = 2*stats.t.sf(abs(fit.slope/se), g-1)
            np.testing.assert_allclose([row.intercept, row.beta, row.r2, row.se_iid, row.p_iid,
                                        row.se_cluster, row.p_cluster],
                                       [fit.intercept, fit.slope, fit.rvalue**2, fit.stderr,
                                        fit.pvalue, se, p], rtol=1e-7)
            if row.model in PANELS:
                _, _, _, xlim, ylim, *_ = PANELS[row.model]
                self.assertTrue(x.between(*xlim).all() and y.between(*ylim).all())
        for label in a.SAMPLES:
            slopes = self.fits[self.fits["sample"].eq(label)].set_index("model").beta
            self.assertAlmostEqual(slopes["EBITDA margin"]-slopes["Interest / revenue"], slopes["Surplus margin"])

    def test_means(self):
        years = self.clean.groupby("id")
        means = self.firms.set_index("id").sort_index()
        np.testing.assert_array_equal(years.size(), means.years)
        for k in ("rate", "debt_sales", "ebitda_margin", "margin", "property_return"):
            np.testing.assert_allclose(years[k].mean(), means[k])

    def test_report(self):
        doc = PdfReader(a.ROOT / "report.pdf")
        self.assertEqual(len(doc.pages), 7)
        for i, page in enumerate(doc.pages, start=1):
            self.assertIn(f"{i}/7", "".join(page.extract_text().split()))
        html = (a.ROOT / "report.html").read_text(encoding="utf-8")
        self.assertEqual(html.count("data:image/png;base64,"), 6)
        self.assertNotIn("/*DATA*/", html)
        self.assertNotIn("<!--PAGES-->", html)


if __name__ == "__main__":
    unittest.main()
