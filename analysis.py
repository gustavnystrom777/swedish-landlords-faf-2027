"""Annual accounts, screening, valuation and regression outputs. Amounts in SEK."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
OUT = ROOT / "results"
CAP = 0.75
SAMPLES = ("Pooled", "2025")
LOCAL_MULTIPLE = 60 / (1.292 + 0.924)  # Two buildings offered together in 2022. See METHODS.md.
VALUATIONS = ("Blend", "Book", "Rent", "6x book", "17x rent", "22x rent", "Local asking price")
MODELS = {
    "Interest vs debt": ("debt_m", "rate"),
    "Interest vs log debt": ("log_debt", "rate"),
    "Surplus margin": ("debt_sales", "margin"),
    "Return on property equity": ("ltv", "property_return"),
    "EBITDA margin": ("debt_sales", "ebitda_margin"),
    "Interest / revenue": ("debt_sales", "interest_sales"),
    "Book ROE": ("ltv", "roe"),
}


def read(name):
    return pd.read_csv(DATA / name, dtype={"org_number": str, "group_parent": str, "industry_sni": str})


def save(table, name):
    OUT.mkdir(exist_ok=True)
    table.to_csv(OUT / name, index=False, float_format="%.12g", lineterminator="\n")


def ratio(a, b):
    return a.div(b.where(b > 0))


def peers():
    p = read("valuation_peers.csv")
    p["book_multiple"] = p.market_msek / p.cost_book_msek
    p["rent_multiple"] = p.market_msek / p.rent_msek
    return p


def peer_check():
    """Benchmark errors when the landlord being valued is omitted from both medians."""
    p = peers()
    rows = []
    for i, peer in p.dropna(subset=["cost_book_msek"]).iterrows():
        rest = p.drop(i)
        b = rest.book_multiple.median() * peer.cost_book_msek
        r = rest.rent_multiple.median() * peer.rent_msek
        for method, v in (("Book", b), ("Rent", r), ("Blend", np.sqrt(b*r))):
            rows.append(dict(landlord=peer.landlord, method=method, estimate_msek=v,
                             market_msek=peer.market_msek, error_pct=100*(v/peer.market_msek-1)))
    return pd.DataFrame(rows)


def value(d, method="Blend", cap=CAP):
    """Price a portfolio before computing the two ratios that use its value."""
    p = peers()
    book = p.book_multiple.median() * d.book_base
    rent = p.rent_multiple.median() * d.revenue
    cases = {"Book": book, "Rent": rent, "6x book": 6*d.book_base,
             "17x rent": 17*d.revenue, "22x rent": 22*d.revenue,
             "Local asking price": LOCAL_MULTIPLE*d.revenue, "Blend": np.sqrt(book * rent)}
    start = cases[method]
    v = np.maximum(start, d.debt / cap)
    equity = v - d.debt
    return d.assign(start_value=start, value=v, value_factor=ratio(v, d.book_base),
                    floor_used=(start < d.debt/cap), property_equity=equity,
                    ltv=100*ratio(d.debt, v).clip(upper=cap),
                    property_return=100*ratio(d.surplus, equity))


def prepare():
    d = read("accounts.csv").merge(read("companies.csv"), on="id", validate="many_to_one")
    d = d.loc[d.screen == "Revenue above SEK 1.5m"].reset_index(drop=True)
    d["year"] = d.period.str[:4].astype(int)
    d["cluster"] = d.group_parent.fillna(d.org_number)
    # The former balance sheet has to meet the start of the current year.
    t = pd.to_datetime(d.period, format="%Y-%m")
    t0 = pd.to_datetime(d.prior_period, format="%Y-%m")
    linked = ((t.dt.year-t0.dt.year)*12 + t.dt.month-t0.dt.month).eq(d.months.fillna(12))
    d["ebitda"] = d.ebit + d.depreciation
    d["surplus"] = d.ebitda - d.interest
    d["ebitda_margin"] = 100*ratio(d.ebitda, d.revenue)
    d["interest_sales"] = 100*ratio(d.interest, d.revenue)
    d["margin"] = 100*ratio(d.surplus, d.revenue)
    d["roe"] = 100*ratio(d.net_income, (d.book_equity + d.prior_equity)/2).where(
        linked & d.book_equity.gt(0) & d.prior_equity.gt(0))
    d["liabilities"] = (d.debt + d.short_liabilities).fillna(d.undivided_liabilities)
    d["liabilities_equity"] = ratio(d.liabilities, d.book_equity)
    d["debt_m"] = d.debt / 1e6
    d["log_debt"] = np.log2(d.debt_m.where(d.debt_m > 0))
    d["debt_sales"] = ratio(d.debt, d.revenue)
    d["sales_debt"] = ratio(d.revenue, d.debt)
    d["rate"] = 100*ratio(d.interest, d.debt)
    d["mean_debt_m"] = ((d.debt+d.prior_debt)/2e6).where(linked & d.prior_debt.gt(0))
    d["mean_debt_rate"] = 100*ratio(d.interest, d.mean_debt_m*1e6)
    d["short_share"] = ratio(d.short_liabilities, d.liabilities)
    disclosed = d[["group_short", "group_long"]].sum(axis=1, min_count=1)
    d["related_share"] = ratio(disclosed, d.liabilities)
    d["book_base"] = d.property_book.fillna(d.fixed_assets)
    d["book_source"] = np.select([d.property_book.notna(), d.fixed_assets.notna()],
                                 ["Buildings and land", "Fixed assets"], default="Missing")
    d["book_assets"] = ratio(d.book_base, d.assets)
    d["book_sales"] = ratio(d.book_base, d.revenue)
    d["other_share"] = ratio(d.other_operating_net, d.revenue)
    d["income_share"] = ratio(d.interest_income, d.revenue)
    d["sales_change"] = ratio(d.revenue, d.prior_revenue).where(linked)
    d["debt_change"] = ratio(d.debt, d.prior_debt).where(linked)
    d["debt_assets"] = ratio(d.debt, d.assets)
    d["interest_liabilities"] = 100*ratio(d.interest, d.liabilities)
    d["financial_residual"] = ratio(d.after_finance - d.ebit + d.interest - d.interest_income.fillna(0),
                                    d.revenue)
    d["transfer_share"] = ratio(d.group_contribution, d.revenue)
    return d


def rules(d, mode="Main"):
    """True means failed. An unknown supplementary flag is never itself evidence of a mismatch."""
    zero = pd.Series(False, index=d.index)
    extra = mode != "Broad"
    rate_test = mode != "No rate cut"
    lo, hi, min_margin, max_margin = {
        "Broad": (0.5, 25, 0, 100),
        "Tight": (2, 15, 20, 75),
    }.get(mode, (1, 18, 10, 85))
    bad_book = (d.book_base > d.assets+2000) | (d.property_book > d.fixed_assets+2000)
    checks = {
        "Outside residential letting": d.industry_sni.fillna("").ne("68201"),
        "Period other than 12 months or unknown": d.months.ne(12),
        "Revenue below or at SEK 1.5m": ~d.revenue.gt(1_500_000),
        "Missing main figures": d[["debt", "short_liabilities", "interest", "ebitda",
                                     "book_base", "assets"]].isna().any(axis=1),
        "Unusable balance or interest": (d.interest <= 0) | (d.book_base <= 0) |
            (d.debt <= 0) | (d.assets <= 0) | (d.short_liabilities < 0) | bad_book |
            d.notes.fillna("").str.contains("balance discrepancy|debt by residual"),
        "Debt / revenue outside range": ~d.debt_sales.between(lo, hi),
        "EBITDA margin outside range": ~d.ebitda_margin.between(min_margin, max_margin),
        "Implied rate outside range": ~d.rate.between(0.5, 10) if rate_test else zero,
        "Low property share or extreme book multiple":
            ((d.book_assets < 0.5) | ~d.book_sales.between(1, 35)) if extra else zero,
        "High short-term liabilities": ((d.short_share > 0.40) | (d.bank_short > 0.25*d.debt)) if extra else zero,
        "Large investments in group companies": (d.group_shares > 0.20*d.assets) if extra else zero,
        "High reported group liabilities": d.related_share.gt(0.25) if extra else zero,
        "Large non-rental items": ((d.other_share > 0.10) | (d.income_share > 0.10)) if extra else zero,
        "Large revenue or debt change": ((d.sales_change > 1.5) | (d.sales_change < 1/1.5) |
            (d.debt_change > 1.5) | (d.debt_change < 1/1.5) |
            (d.mean_debt_m.isna() & d.prior_debt.eq(0) & d.debt.gt(0))) if extra else zero,
    }
    return pd.DataFrame(checks, index=d.index).fillna(False)


def sample(d, label):
    return d.loc[d.year.eq(2025)] if label == "2025" else d


def screening(d):
    flags = rules(d)
    d = d.copy()
    d["kept"] = ~flags.any(axis=1)
    d["first_reason"] = flags.idxmax(axis=1).where(~d.kept, "Kept")
    d["all_reasons"] = [" | ".join(flags.columns[row]) for row in flags.to_numpy()]
    flow = []
    for label in SAMPLES:
        s = sample(d, label)
        remain = len(s)
        flow.append([label, "Original company-years", 0, remain, s.id.nunique()])
        for name in flags:
            lost = s.first_reason.eq(name)
            remain -= lost.sum()
            s = s[~lost]
            flow.append([label, name, lost.sum(), remain, s.id.nunique()])
        assert len(s) == remain and s.kept.all()
    return d, pd.DataFrame(flow, columns=["sample", "step", "removed", "remaining", "companies"])


def regression(d, x, y, year_effects=False):
    """Unweighted OLS. Ordinary t test and finite-sample corrected cluster inference."""
    s = d.dropna(subset=[x, y])
    X = sm.add_constant(s[[x]], has_constant="add")
    if year_effects:
        X = X.join(pd.get_dummies(s.year, prefix="year", drop_first=True, dtype=float))
    fit = sm.OLS(s[y], X).fit()
    groups = s.cluster
    robust = fit.get_robustcov_results(cov_type="cluster", groups=groups,
                                         use_correction=True, df_correction=True, use_t=True)
    lo, hi = robust.conf_int()[1]
    return dict(x=x, y=y, n=len(s), companies=s.id.nunique(), groups=groups.nunique(),
                intercept=fit.params.iloc[0], beta=fit.params.iloc[1], r2=fit.rsquared,
                se_iid=fit.bse.iloc[1], p_iid=fit.pvalues.iloc[1],
                se_cluster=robust.bse[1], p_cluster=robust.pvalues[1], low95=lo, high95=hi)


def models(d):
    return pd.DataFrame([dict(sample=label, model=name, **regression(sample(d, label), x, y))
                         for label in SAMPLES for name, (x, y) in MODELS.items()])


def checks(pool, clean):
    rows = []
    main = list(MODELS)[:4]
    for label in SAMPLES:
        s = sample(clean, label)
        all_rows = sample(pool, label)

        def add(case, frame, names=main, by_year=False):
            for name in names:
                x, y = MODELS[name]
                rows.append(dict(sample=label, test=case, model=name, at_floor=frame.floor_used.sum(),
                                 **regression(frame, x, y, by_year)))

        add("Main", s)
        if label == "Pooled":
            add("Year effects", s, by_year=True)
        for mode in ("Broad", "Tight", "No rate cut"):
            add(mode, value(all_rows[~rules(all_rows, mode).any(axis=1)]))
        add("Direct property line", s[s.property_book.notna()])
        add("No source differences", s[~s.notes.fillna("").str.contains("sources differ")])
        add("Extra checks for unusual items", s[s.additional_checks == ""])
        add("Full three years", s[s.id.isin(clean.id.value_counts().loc[lambda n: n == 3].index)])
        if label == "Pooled":
            # Use only consecutive accepted years within a company.
            ordered = s.sort_values(["id", "period"])
            previous = ordered.groupby("id").shift()
            matched = ordered.prior_period.eq(previous.period) & ordered.year.sub(previous.year).eq(1)
            changes = ordered[matched].copy()
            for col in {k for name in main for k in MODELS[name]}:
                changes[col] = changes[col] - previous.loc[matched, col]
            add("Changes within a company", changes)

        add("Without largest 1% of debts", s[s.debt <= s.debt.quantile(0.99)])
        add("Without known parents", s[s.group_parent.isna()])
        if label == "Pooled":
            add("2023 to 2025 only", s[s.year.between(2023, 2025)])
        add("Without largest 10% of debts", s[s.debt <= s.debt.quantile(0.90)])
        add("Bank debt at least 75% of long debt", s[s.bank_long >= 0.75*s.debt])
        add("Closing book equity at least 5% of assets", s[s.book_equity >= 0.05*s.assets], ["Book ROE"])
        add("No value floor needed", s[~s.floor_used], main[3:])
        add("70% ceiling", value(s, cap=0.70), main[3:])
        for method in VALUATIONS[1:]:
            add(method, value(s, method), main[3:])
        avg = s[s.mean_debt_m.gt(0)]
        rows.append(dict(sample=label, test="Average opening and closing debt", model=main[0],
                         at_floor=avg.floor_used.sum(), **regression(avg, "mean_debt_m", "mean_debt_rate")))
    return pd.DataFrame(rows)


METRICS = ["revenue", "debt", "interest", "ebitda", "surplus", "assets", "value", "property_equity",
           "debt_sales", "rate", "ltv", "ebitda_margin", "margin", "property_return", "roe", "value_factor"]


def run():
    pool, flow = screening(prepare())
    clean = value(pool[pool.kept].copy())
    # These signs can have ordinary explanations. Test the result without them as well.
    middle = clean.groupby("id").ebitda_margin.transform("median")
    flags = pd.DataFrame({
        "Large other operating items": clean.other_share.abs().gt(.10),
        "Other financial items": clean.financial_residual.abs().gt(.10),
        "Group transfers": clean.transfer_share.abs().gt(.10),
        "Unusual margin for this company": (clean.ebitda_margin - middle).abs().gt(20),
        "Sources differ": clean.notes.fillna("").str.contains("sources differ"),
    })
    clean["additional_checks"] = [" | ".join(flags.columns[row]) for row in flags.to_numpy()]
    # One row per company for the histograms. Mean of ratios, equal weight per available year.
    groups = clean.groupby(["id", "org_number", "company", "postal_town"], dropna=False)
    extra = ["net_income", "short_liabilities", "book_equity", "property_book", "fixed_assets"]
    firms = groups[METRICS + extra].mean().join(groups.size().rename("years")).reset_index()
    panels = {label: sample(clean, label) for label in SAMPLES}
    panels["Company means"] = firms
    panels.update({str(yr): row for yr, row in clean.groupby("year") if yr != 2025})
    summary = pd.DataFrame([dict(sample=label, metric=k, n=s[k].count(), mean=s[k].mean(),
                                 median=s[k].median(), p25=s[k].quantile(.25), p75=s[k].quantile(.75))
                            for label, s in panels.items() for k in METRICS])
    results = models(clean)
    scenarios = []
    for method in VALUATIONS:
        v = value(clean, method)
        cols = ["id", "company", "period", "book_base", "start_value", "value", "value_factor",
                "floor_used", "ltv", "property_equity", "property_return"]
        scenarios.append(v[cols].assign(method=method))
    for name, frame in {"valuations": pd.concat(scenarios), "screening": pool, "filter_counts": flow, "company_years": clean,
                        "company_means": firms, "summary": summary, "regressions": results,
                        "sensitivity": checks(pool, clean), "multiples": peers(), "peer_check": peer_check()}.items():
        save(frame, name+".csv")
    print(results[["sample", "model", "n", "companies", "groups", "beta", "r2", "p_iid", "p_cluster"]]
          .to_string(index=False))
    return clean, firms, results, summary, flow


if __name__ == "__main__":
    run()
