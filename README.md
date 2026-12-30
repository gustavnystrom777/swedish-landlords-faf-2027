# Debt and returns for Swedish landlords

[Read the seven-page report](report.pdf) · [Download the interactive report](https://github.com/gustavnystrom777/swedish-landlords-faf-2027/raw/refs/heads/main/report.html) · [Methods](METHODS.md) · [Company list](results/company_means.csv)

We screened **1,670 annual accounts from 558 companies** on the [FAF 2027 list](https://www.hyresgastforeningen.se/globalassets/hyresvardar-faf-2027.pdf). The main comparison covers **402 accounts from 195 residential landlords**. The second comparison uses **132 companies in 2025**. Each row represents a legal entity. Some companies belong to the same group.

To search by company, number or town, download the raw `report.html` file and open it in a browser. It works offline. Choose **Company register** to inspect the accounts, check exclusions, compare value estimates or export a CSV file.

## What we found

Companies with more debt relative to revenue had higher EBITDA margins. The difference in interest costs was larger. For **one extra year of revenue in long-term debt**, the fitted EBITDA margin was **1.04 percentage points higher**, interest as a share of revenue was **3.42 points higher** and the surplus margin was **2.38 points lower**.

![Surplus margin and long-term debt relative to revenue, all years and 2025](figures/surplus.png)

Surplus is EBITDA less interest expense. It approximates earnings before tax and principal payments. It leaves out investment and changes in working capital. EBITDA includes company overhead, so it can differ from property net operating income.

| Mean of annual ratios | All 402 accounts | 2025 only |
|---|---:|---:|
| Long-term debt / revenue | 8.37× | 8.42× |
| Interest expense / long-term debt | 3.86% | 3.67% |
| EBITDA / revenue | 50.53% | 51.97% |
| Surplus / revenue | 18.82% | 21.48% |
| Debt / estimated property value | 35.65% | 35.63% |
| Surplus / estimated property equity | 1.48% | 1.69% |

## How strong are the links?

Each row gives the fitted difference in **percentage points** for the step shown. Each regression includes an intercept. The first p-value treats rows as independent. The second allows for links within companies and known groups.

| Outcome and step | Period | n | Difference | p | Group p | R² |
|---|---|---:|---:|---:|---:|---:|
| Interest rate, +SEK 100m debt | All | 402 | −0.023 | 0.253 | 0.097 | 0.0033 |
| | 2025 | 132 | −0.008 | 0.742 | 0.505 | 0.0008 |
| Surplus margin, +1× debt / revenue | All | 402 | −2.384 | <0.001 | <0.001 | 0.2013 |
| | 2025 | 132 | −2.257 | <0.001 | <0.001 | 0.2100 |
| Surplus / property equity, +10 points loan-to-value | All | 402 | −0.467 | <0.001 | <0.001 | 0.0996 |
| | 2025 | 132 | −0.320 | 0.005 | 0.014 | 0.0589 |

**Interest rates.** Debt size alone explains little of the variation in implied rates. On a log scale the estimate is −0.083 points per doubling of debt. Its group p-value is 0.064. There is little evidence of a discount in 2025.

**Returns.** The margin result survives tighter checks for unusual income, costs and group transfers. Comparing changes within the same company gives a similar estimate with more uncertainty. The results describe associations. Interest is part of the surplus formula, so some of the link follows from the arithmetic.

**Property values.** We combine book amounts with 2025 rent and value data from six Stockholm-area landlords. We cap estimated loan-to-value at 75%. No main estimate needed the cap. A fixed book multiple reverses the sign of the return slope. We cannot draw a firm conclusion about how debt affects returns on property equity.

## Figures and data

- [Operating margin](figures/ebitda.png) · [Interest by debt size](figures/interest.png) · [Interest on a log scale](figures/interest_log.png) · [Property equity](figures/equity.png)
- [Histograms](figures/distributions.png) give each company one vote using its average over one to three accepted years, alongside 2025 alone.
- [Full register](data/companies.csv) · [Original amounts and sources](data/accounts.csv) · [Reasons for exclusion](results/screening.csv) · [Counts by rule](results/filter_counts.csv)
- [Annual observations](results/company_years.csv) · [Company averages](results/company_means.csv) · [Means, medians and quartiles](results/summary.csv)
- [Regressions and 95% intervals](results/regressions.csv) · [Sensitivity tests](results/sensitivity.csv) · [Value estimates](results/valuations.csv) · [Peer checks](results/peer_check.csv)

## Rebuild

The saved inputs are in `data/`. The analysis runs offline once the packages are installed. We used Python 3.14.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python report.py
.venv/bin/python -m unittest -v
```

`report.py` rebuilds the tables, figures and HTML. To update the PDF, open the HTML in Chrome, choose **Print report** and save as PDF on A4 paper at 100% scale with margins and browser headers off. The register stays in the HTML.
