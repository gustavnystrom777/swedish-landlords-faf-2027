"""Rebuild the English report, plots, and company register from the saved inputs."""
import base64
import html
import json

import pandas as pd

from analysis import OUT, ROOT, SAMPLES, CAP, peers, read, run
from figures import build, PLOTS


def number(v, decimals=2):
    return f"{v:,.{decimals}f}".replace("-", "−")


def probability(v):
    return "&lt;0.001" if v < .001 else number(v, 3)


def table(headers, rows, css=""):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{v}</td>" for v in row) + "</tr>" for row in rows)
    return f'<div class="scroll"><table class="{css}"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def plot(file, alt):
    png = base64.b64encode((PLOTS / (file+".png")).read_bytes()).decode()
    return f'<img alt="{alt}" src="data:image/png;base64,{png}">'


def page(n, title, body):
    return f"""<section class="sheet" id="p{n}">
    <header><span>Swedish rental housing &nbsp; / &nbsp; FAF 2027</span><span>30 December 2026</span></header>
    <h1>{title}</h1>{body}
    <footer><span>Company accounts &nbsp; · &nbsp; SEK million unless stated</span><span>{n} / 7</span></footer>
    </section>"""


def pages(clean, firms, fits, summary, flow):
    ss = pd.read_csv(OUT / "sensitivity.csv")
    fy = clean[clean.year == 2025]
    stats = summary.set_index(["sample", "metric"])
    def metric(k, col="mean", sample="Pooled"):
        return stats.loc[(sample,k),col]

    def model(name, sample="Pooled"):
        return fits[(fits["sample"]==sample) & (fits.model==name)].iloc[0]

    rows = []
    for label, key, unit in [
        ("Revenue","revenue",""), ("Long-term debt","debt",""), ("Interest expense","interest",""),
        ("EBITDA","ebitda",""), ("Surplus after interest","surplus",""),
        ("Debt / revenue","debt_sales","×"), ("Implied interest rate","rate","%"),
        ("EBITDA margin","ebitda_margin","%"), ("Surplus / revenue","margin","%"),
        ("Estimated property value","value",""), ("Estimated loan-to-value","ltv","%"),
        ("Surplus / property equity","property_return","%"), ("Book return on equity","roe","%")]:
        rows.append([label]+[number(metric(key, col, sample)/(1 if unit else 1e6))+unit
                             for sample in SAMPLES for col in ("mean","median")])
    top = table(["Measure", "All · mean", "All · median", "2025 · mean", "2025 · median"], rows)
    pooled, single = (model("Surplus margin", a) for a in SAMPLES)
    yield page(1, "Debt and returns for Swedish landlords", f"""
    <p class="lead">Landlords with more debt relative to revenue had higher operating margins. Higher interest costs more than offset that advantage.</p>
    <p>Across {len(clean)} annual accounts from {len(firms)} companies, one extra year of revenue in long-term debt was associated with a <strong>{number(abs(pooled.beta))} percentage point lower surplus margin</strong>. In {len(fy)} accounts for 2025 the gap was {number(abs(single.beta))} points. The figures show associations only.</p>
    <h2>Average company accounts</h2>{top}
    <p class="note">The pooled columns give each company-year one vote. Each 2025 column gives each company one vote. Book return uses positive opening and closing equity ({int(metric('roe','n'))} and {int(metric('roe','n','2025'))} cases). Very small equity balances produce extreme returns. The median is more informative here.</p>
    <h2>What the numbers mean</h2>
    <p><b>Operating income.</b> EBITDA is operating profit plus depreciation and write-downs. It includes company overhead. Property-level net operating income is rarely available separately.</p>
    <p><b>Surplus.</b> EBITDA less interest is a proxy for earnings before tax and principal payments. It leaves out capital spending and changes in working capital. It cannot be read as cash available to distribute.</p>
    <p><b>Equity.</b> Property equity is estimated property value less long-term debt. The link between return and debt changes sign with the valuation method. Book return uses net income and average recorded equity.</p>""")

    e, i = model("EBITDA margin"), model("Interest / revenue")
    tests_margin = ss[ss.model.eq("Surplus margin") & ss["sample"].eq("Pooled")].set_index("test")
    strict, change = (tests_margin.loc[k] for k in ("Extra checks for unusual items", "Changes within a company"))
    yield page(2,"Debt and the operating margin",f"""
    <p>Debt of 5× means that long-term debt equals five years of revenue. Each dot is one set of accounts. The line is a separate least-squares fit for each panel.</p>
    <h2>1 &nbsp; Before interest</h2>
    {plot("ebitda", "EBITDA margin by long-term debt divided by revenue")}
    <p>For each additional 1× of debt, EBITDA margin was {number(e.beta)} percentage points higher on average. Interest expense as a share of revenue was {number(i.beta)} points higher.</p>
    <h2>2 &nbsp; After interest</h2>
    {plot("surplus", "Surplus margin by long-term debt divided by revenue")}
    <p>Subtracting {number(i.beta)} from {number(e.beta)} gives the {number(pooled.beta)} point slope. Part of this relationship follows directly from the definition of surplus.</p>
    <p>After extra checks for unusual items, the slope was {number(strict.beta)} points ({int(strict.n)} accounts). Comparing consecutive years within the same company gave {number(change.beta)} points ({int(change.n)} changes, group p = {probability(change.p_cluster)}).</p>
    <p class="note">β is the slope in percentage points per unit on the horizontal axis. The plots give two-sided p-values treating rows as independent. Page 7 also allows observations from the same company or group to move together.</p>""")

    linear, log = model("Interest vs debt"),model("Interest vs log debt")
    yield page(3,"Do larger borrowers pay less?",f"""
    <p>We divide annual interest expense by long-term debt at year-end. This is an implied rate. It can differ from a bank quote when debt changes during the year or interest also covers short-term loans.</p>
    <h2>3 &nbsp; Debt in SEK million</h2>
    {plot("interest", "Implied interest rate by year-end debt in SEK million")}
    <p>An extra SEK 100 million of debt corresponds to {number(100*linear.beta,3)} percentage points in the pooled fit. Debt size alone explains {number(100*linear.r2)}% of the variation in implied rates. A few very large firms have a strong influence on this line.</p>
    <h2>4 &nbsp; Debt on a logarithmic scale</h2>
    {plot("interest_log", "Implied interest rate by debt on a base-two log scale")}
    <p>Here the slope measures the difference for a doubling of debt. The pooled difference is {number(log.beta,3)} points. Its p-value rises from {probability(log.p_iid)} to {probability(log.p_cluster)} after grouping related observations. The 2025 slope is close to zero.</p>
    <p class="note">In the main sample, implied rates range from 0.5% to 10% by design. The results file tests other screens and the average of opening and closing debt. The slope varies across these checks.</p>""")

    methods = {"Main":"Combined estimate","Book":"2.49 × book value","Rent":"19.46 × revenue",
               "6x book":"Six times book value","17x rent":"17 times revenue","22x rent":"22 times revenue",
               "Local asking price":'<a href="https://bjurforsnaringsliv.se/app/uploads/2022/06/2022-05-nar-de-blaser-1.pdf#page=3">2022 asking price</a> · 27.08× revenue'}
    tests = ss[ss.model.eq("Return on property equity")].set_index(["test","sample"])
    rows = []
    for test, label in methods.items():
        a,b = (tests.loc[(test,x)] for x in SAMPLES)
        rows.append([label, number(10*a.beta,3), probability(a.p_cluster), int(a.at_floor),
                     number(10*b.beta,3), probability(b.p_cluster), int(b.at_floor)])
    senses = table(["Valuation","All · Δ","p","At cap","2025 · Δ","p","At cap"],rows)
    p = peers()
    B, R = p.book_multiple.median(), p.rent_multiple.median()
    ret = model("Return on property equity")
    yield page(4,"What is the property equity worth?",f"""
    <p>Book values depend on when a property was bought and how much has been written off. We use two estimates to reduce reliance on either one.</p>
    <p><b>Book estimate.</b> {B:.2f} × buildings and land. The factor is the median market-to-book ratio for four municipal landlords. Where that line is missing, we use fixed assets ({clean.property_book.isna().sum()} of {len(clean)} observations). This can include financial holdings.</p>
    <p><b>Revenue estimate.</b> {R:.2f} × annual revenue. The factor is the median value-to-rent ratio for six Stockholm-area landlords. We use 2025 benchmarks for all years.</p>
    <div class="equation">Estimated value = max(√(book estimate × revenue estimate), debt / {CAP:.2f})</div>
    <p>We give both estimates equal weight on a log scale. SBAB gives a usual lending range of 50–75% for property firms and housing cooperatives. We impose a {CAP:.0%} ceiling on estimated loan-to-value (LTV). No main observation needed adjustment.</p>
    <h2>5 &nbsp; Surplus divided by estimated property equity</h2>
    {plot("equity","Surplus divided by estimated property equity versus estimated loan-to-value")}
    <p>At 10 points higher LTV, fitted return is {number(abs(10*ret.beta),2)} points lower. The sign reverses under a fixed book multiple. The result depends on the valuation assumption.</p>
    {senses}
    <p class="note">Δ is the fitted difference for 10 percentage points of LTV. The p-values in this table allow for clustering. At cap counts observations where the model raised value to debt / 0.75. Both axes use the same estimate. The last case uses one Traneberg listing. The sale price is unknown.</p>""")

    counts = firms.years.value_counts()
    yield page(5,"How the companies are distributed",f"""
    <p>Each histogram counts companies. On the left each company contributes its average annual ratio over the years that passed the screen. On the right each contributes only its 2025 ratio. The dashed line marks the mean.</p>
    {plot("distributions","Histograms of implied rates, debt multiples and EBITDA margins for company averages and 2025")}
    <h2>Why these averages differ from page 1</h2>
    <p>{counts.get(3,0)} companies supplied three usable years, {counts.get(2,0)} supplied two and {counts.get(1,0)} supplied one. The left panels give each company the same weight. The pooled regressions give more weight to companies with more usable years.</p>
    <p>EBITDA fell short of interest expense in {int((clean.surplus<0).sum())} of {len(clean)} annual accounts, including {int((fy.surplus<0).sum())} of {len(fy)} in 2025. Debt principal and capital spending would need further funding in those cases.</p>""")


    labels = [
        "Original accounts", "Outside residential letting (SNI 68201)", "Duration unknown or other than 12 months",
        "Revenue no more than SEK 1.5m", "Missing inputs", "Unusable amounts or balance sheet",
        "Debt / revenue outside 1–18×", "EBITDA margin outside 10–85%",
        "Implied rate outside 0.5–10%", "Property share below 50% or book / revenue outside 1–35×",
        "Large short-term liabilities", "Large investments in group companies",
        "Large liabilities to group companies", "Other income may distort the results",
        "Large change in debt or revenue",
    ]
    blocks = [flow.loc[flow["sample"].eq(label)].reset_index(drop=True) for label in SAMPLES]
    rows = [[name, *[int(group.loc[j,k]) if j or k!="removed" else "–"
                     for group in blocks for k in ("removed","remaining")]] for j,name in enumerate(labels)]
    filt = table(["Rule", "Out", "All left", "Out", "2025 left"],rows,"small")
    by_year = ", ".join(f"{yr} ({n})" for yr,n in clean.groupby("year").size().items())
    yield page(6,"Which accounts were kept?",f"""
    <p>Of 1,377 entries, 724 looked like companies. After merging duplicates, 558 had latest revenue above SEK 1.5 million. We screen up to three recent years per company, one year at a time.</p>
    <p>Debt and revenue can sit in different subsidiaries. A sale, major repair or refinancing can dominate a single year. These rules select more comparable accounts. They also leave out genuine low-debt and distressed landlords.</p>
    {filt}
    <p class="note">Each row counts the first reason for exclusion. The audit file records all failed rules. Remaining years by closing date are {by_year}.</p>
    <h2>How the financing checks work</h2>
    <p>Short-term liabilities may be up to 40% of total liabilities. Disclosed short bank debt may be up to 25% of long-term debt. Shares in group companies may be up to 20% of assets and disclosed group liabilities up to 25% of total liabilities.</p>
    <p>We exclude positive net other operating items or interest income above 10% of revenue. If consecutive years are available, the larger debt and revenue readings must each be within 1.5 times the smaller reading. Undisclosed group items are unknown and may escape these checks.</p>
    <p>We require positive long-term debt, interest, assets and a book base. We omit estimated residual debt, inconsistent property balances and missing EBITDA. The register keeps every excluded row.</p>
    <p>Extra checks on page 2 also set aside source differences, unusual margins and transfers or other operating or financial items above 10% of revenue in either direction. A change of more than 20 points from a company’s median margin counts as unusual.</p>
    <p class="note">The original register includes 84 companies below or at the revenue limit, 48 with revenue unavailable, 21 uncertain matches and five banks or insurers. See the company and roster files for coverage.</p>""")

    names = {"Interest vs debt":"Interest · SEK m","Interest vs log debt":"Interest · doubling",
             "Surplus margin":"Surplus / revenue","Return on property equity":"Surplus / equity",
             "EBITDA margin":"EBITDA margin", "Interest / revenue":"Interest / revenue",
             "Book ROE":"Book ROE"}
    def fit_table(label):
        rows = []
        for r in fits[fits["sample"]==label].itertuples():
            dec = 6 if r.x=="debt_m" else 4
            rows.append([names[r.model], r.n, r.groups, number(r.beta, dec), probability(r.p_iid),
                         probability(r.p_cluster), number(r.r2,4)])
        return table(["Outcome","n","Groups","Slope","p","Group p","R²"],rows,"small")
    peer_rows = [[html.escape(t.landlord),number(t.rent_msek,1),number(t.market_msek,1),
                  "–" if pd.isna(t.cost_book_msek) else number(t.cost_book_msek,0),
                  f'<a href="{t.source}#page={t.pdf_pages.split()[0]}">pp. {t.pdf_pages.replace(" ",", ")}</a>']
                  for t in p.itertuples()]
    refs = table(["Landlord","Rent","Market value","Cost book","Report"],peer_rows,"small")
    yield page(7,"Regression results and sources",f"""
    <p>Each row is a separate linear regression with an intercept. Outcomes are percentages. Interest uses debt in SEK million or log₂ debt. Margins and interest / revenue use debt / revenue. Both equity returns use LTV in percentage points.</p>
    <h2>All company-years</h2>{fit_table('Pooled')}
    <h2>2025 only</h2>{fit_table('2025')}
    <p class="note">p tests a zero slope under independent errors with constant variance. Group p allows unequal variance and related observations within the same known parent group. Unmatched firms form their own clusters. Both tests are two-sided. See the results file for intercepts, errors and 95% group intervals. Tests treat estimated values as fixed.</p>
    <h2>2025 benchmarks &nbsp; · &nbsp; SEK million</h2>{refs}
    <p class="note">Only the first four companies report properties at cost. Project coverage varies. Leaving each of the four out in turn, our combined estimate missed its reported value by 6–11%. Private firms may differ more. Regressions use legal entities.</p>
    <p class="note">Sources include the <a href="https://www.hyresgastforeningen.se/globalassets/hyresvardar-faf-2027.pdf">FAF list</a>, <a href="https://genomsyn.se/api">Genomsyn</a>, <a href="https://www.starkabolag.se/">Starkabolag</a> and <a href="https://www.sbab.se/download/18.521ef89919cdfb3fcbc4c8/1773849015253/SBAB%20%C3%85R%202025_260320_SVE.pdf#page=133">SBAB, 2025, p. 133</a>. Individual sources are linked in the searchable register and the accounts file. FAF 2027 is the name of the list.</p>""")


def register(clean, firms):
    """The register also retains partial accounts outside the regression sample."""
    def records(frame):
        return json.loads(frame.to_json(orient="records", force_ascii=False))
    screening = pd.read_csv(OUT / "screening.csv")
    kept = set(clean.id)
    data = read("companies.csv")
    data["used"] = data.id.isin(kept)
    accounts = read("accounts.csv")
    accounts["ebitda"] = accounts.ebit + accounts.depreciation
    accounts["ebitda_margin"] = 100*accounts.ebitda / accounts.revenue.where(accounts.revenue>0)
    accounts["rate"] = 100*accounts.interest / accounts.debt.where(accounts.debt>0)
    accounts["debt_sales"] = accounts.debt / accounts.revenue.where(accounts.revenue>0)
    accounts["surplus"] = accounts.ebitda - accounts.interest
    accounts["margin"] = 100*accounts.surplus / accounts.revenue.where(accounts.revenue>0)
    keys = ["id", "period"]
    accounts = accounts.merge(screening[keys+["all_reasons","roe","kept"]], on=keys, how="left")
    accounts = accounts.merge(clean[keys+["value","value_factor","ltv","property_equity","property_return","book_source"]],
                              on=keys, how="left")
    valuations = pd.read_csv(OUT / "valuations.csv").drop(columns=["company", "start_value", "book_base", "property_equity"])
    payload = dict(companies=records(data), accounts=records(accounts), averages=records(firms),
                   valuations=records(valuations))
    return json.dumps(payload,ensure_ascii=False,allow_nan=False,separators=(",",":")).replace("</", "<\\/")


if __name__ == "__main__":
    clean, firms, fits, summary, flow = run()
    build(clean, firms, fits)
    template = (ROOT / "template.html").read_text(encoding="utf-8")
    page_body = "".join(pages(clean, firms, fits, summary, flow))
    (ROOT / "report.html").write_text(
        template.replace("<!--PAGES-->", page_body).replace("/*DATA*/", register(clean, firms)), encoding="utf-8")
