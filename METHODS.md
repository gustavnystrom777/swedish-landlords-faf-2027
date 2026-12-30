# How the analysis works

## Coverage

The starting point is [Hyresgästföreningen's FAF 2027 list](https://www.hyresgastforeningen.se/globalassets/hyresvardar-faf-2027.pdf). The list has names and no company numbers. The [roster](data/roster.csv) records the PDF page, category and row number for each entry. It leaves out private names outside company names.

| Entry type | Count |
|---|---:|
| Housing cooperatives | 291 |
| Individuals | 194 |
| Joint owners without a clear company | 85 |
| Other associations, foundations and religious bodies | 79 |
| Public bodies and unclear entries | 4 |
| Possible companies | 724 |
| Total | 1,377 |

The 724 possible companies became 716 records after merging duplicate matches. Matching used current and former names, alternative spellings, registers and, where possible, property references. A name match can be wrong. The company ID is the first corresponding row number. Town means the company's postal town at collection. Property locations can differ.

The [register](data/companies.csv) includes 84 companies with latest revenue at or below SEK 1.5 million, 48 with unknown revenue, 21 uncertain matches and five banks or insurers. The remaining 558 had revenue strictly above SEK 1.5 million. Of these, 555 have three accounts, two have two and one has one. The [accounts file](data/accounts.csv) also keeps available amounts for companies outside this sample. Its 1,948 rows include 1,670 rows for the 558 companies.

The data are a December 2026 snapshot. The starting register and most account amounts come from the first revision of this repository, [commit `eda009b`](https://github.com/gustavnystrom777/swedish-landlords-faf-2027/tree/eda009bbea6a76e64e3c49756cc9964988fe197e). The new input files add property values at cost, fixed assets, group balances, bank debt and other items where reported. Use `id` and `period` to join the files. Each account links to its sources. All calculations can be run on the saved data. Matching names and reading original reports were separate research steps.

Sources include [Genomsyn](https://genomsyn.se/), [Starkabolag](https://www.starkabolag.se/), other public registers and individual annual reports. The analysis uses the accounts of each legal entity, including parent-only accounts where relevant. It never substitutes a consolidated group for an operating subsidiary. Group accounts serve as valuation benchmarks.

## Accounting definitions

Amounts are in SEK unless the column says `msek` or ends in `_m`. Ratios named `rate`, `ltv`, `margin`, `ebitda_margin`, `interest_sales`, `property_return` and `roe` are percentages. Other shares used for screening are fractions. Blank fields mean information is missing or the ratio has no valid denominator.

| Field | Calculation or meaning |
|---|---|
| Revenue, R | Annual net sales. Three source rows use total operating revenue and carry a note. |
| Debt, D | Closing long-term liabilities, including long-term group loans. |
| Interest, I | Interest expense and similar charges, shown as a positive cost. It may also include charges on short-term debt. |
| EBITDA, E | Operating profit plus depreciation and write-downs. This includes overhead and can include one-off items. |
| Surplus, S | E − I. Before tax, principal repayments, capital expenditure and changes in working capital. |
| Debt multiple and its inverse | D / R and R / D. |
| Implied interest rate | 100 × I / D. A check uses the mean of consecutive opening and closing debt. |
| Operating and surplus margins | 100 × E / R and 100 × S / R. |
| Loan-to-value, LTV | 100 × D / estimated property value. |
| Return on property equity | 100 × S / (estimated property value − D). |
| Book ROE | 100 × net income / mean opening and closing book equity. Both balances must be positive and the periods must connect. |
| Liabilities / equity | (Long-term + short-term liabilities) / positive book equity. Provisions and untaxed reserves are separate. |

The `notes` field records corrections, cross-source differences and amounts derived from other lines. When possible, the previous balance sheet comes from the adjacent statement, even for the oldest observation. A prior year used to compute an opening amount does not add a regression row. Some tables report thousands of SEK while filings report exact SEK. A discrepancy flag alone does not establish that the main amount is wrong. One test removes those rows.

We leave uncertain interest figures blank. We never use net financial expense as interest. In some cases, separate EBITDA and EBIT amounts allow us to recover the depreciation charge. When depreciation is unknown and a reported EBITDA merely repeats operating profit, we leave calculated EBITDA blank. Missing accounts can be concentrated in a group. For example, 46 of the 84 companies missing latest EBITDA have the same registered parent.

## Selection

Years refer to the end of the accounting period. We use up to the last three available accounts per company, then test each year separately. The pooled sample contains 2 rows for 2022, 118 for 2023, 141 for 2024, 132 for 2025 and 9 for 2026. We chose 2025 for the single-year comparison because only 30 of the 558 companies had a 2026 filing in the snapshot. A separate check uses 2023–2025 alone.

The following rules aim to put the property's revenue, expenses and debt in the same legal entity. The limits are judgement calls. They exclude some genuine low-risk companies, distressed borrowers and firms with large repairs or refinancing. We retain negative surplus margins. The results describe leveraged residential landlords that pass the rules.

1. Require residential letting as the registered activity (SNI 68201), a known 12-month period and annual revenue over SEK 1.5 million. Some companies also rent commercial space.
2. Require EBITDA, non-negative short-term liabilities and positive assets, debt, interest and book base. Drop debt calculated only as a balance-sheet residual and flagged balance discrepancies. Allow SEK 2,000 for rounding when checking the book base against assets and property against fixed assets.
3. Keep debt of 1–18 times revenue, EBITDA margins of 10–85% and implied interest of 0.5–10%, including the boundaries. Extreme values may reflect financing elsewhere in a group, sales, repairs or unusual loan terms.
4. Require the book base to cover at least 50% of assets and lie between 1 and 35 times sales. These checks reduce the risk of valuing a holding company or a business with little property.
5. Limit short-term liabilities to 40% of total liabilities and reported short-term bank debt to 25% of long-term debt. Limit reported shares in group companies to 20% of assets and reported debts to group companies to 25% of liabilities.
6. Exclude positive net other operating items or interest income above 10% of sales. Exclude changes in debt or sales where the larger of two consecutive values is more than 1.5 times the smaller positive value. A move from zero debt to positive debt also fails.
7. For supplementary checks, unknown values cannot trigger an exclusion. Some financial structures can escape detection. Only 93 accepted accounts show a separate long-term bank debt figure. We also run a test restricted to the 71 accounts where that line covers at least 75% of long-term debt.

[Screening](results/screening.csv) gives every failed rule. [Filter counts](results/filter_counts.csv) charge each removal to the first failed rule. Missing amounts can cause several failures. The count of 402 accepted rows is independent of the order of the rules.

## Estimating property value

We take buildings and land at book value for 102 accounts. For the other 300 we use fixed assets, which can include equipment and investments. The column `book_source` records which amount we used. Call that amount B. The [2025 benchmark reports and page numbers](data/valuation_peers.csv) supply two multiples.

- Median reported market value / property at cost across four municipal landlords is **2.4944×**.
- Median market value / annual rent across six landlords is **19.4636×**. Heba and John Mattson report property at fair value, so they contribute only to this multiple.

The benchmarks include premises and parking. Project coverage differs. Svenska Bostäder and Stockholmshem use completed properties for the value comparison. Familjebostäder and Förvaltaren include projects. We use annual revenue as a substitute for rent and keep the 2025 multiples fixed across all years. The model cannot capture local rents, building condition, freehold status or annual price changes.

```text
book estimate       = 2.4944 × B
revenue estimate    = 19.4636 × R
initial value       = square root of (book estimate × revenue estimate)
final value V       = larger of initial value and D / 0.75
company multiplier  = V / B
property equity     = V − D
```

The code uses unrounded medians. The geometric mean gives equal weight to the two estimates on a log scale. It allows a higher multiplier where rent is high relative to book cost. This is a working estimate. In a [check leaving one municipal landlord out at a time](results/peer_check.csv), absolute errors for the combined estimate were 5.6–11.3%. The median absolute error was about 8.5% for the combined estimate, 4.4% for the revenue estimate and 11.8% for the book estimate. Four large landlords give limited evidence about small private portfolios.

[SBAB's 2025 annual report, page 133](https://www.sbab.se/download/18.521ef89919cdfb3fcbc4c8/1773849015253/SBAB%20%C3%85R%202025_260320_SVE.pdf#page=133) describes lending to property companies and housing cooperatives usually in the range of 50–75% of market value. We use 75% as a modelling limit based on that lender's practice. Actual terms vary. A bank may use a different debt amount. The floor keeps V above D in every case. It binds for zero main observations, 34 observations using revenue alone and 29 observations in the broad sample with the combined estimate. A 70% limit leaves the main results unchanged.

The [scenario file](results/valuations.csv) includes the starting value, the value after applying the ceiling, the effective multiplier and the resulting ratios. It also tests six times book, 17 or 22 times revenue, and a local comparison. [Bjurfors listed two buildings in Traneberg in 2022](https://bjurforsnaringsliv.se/app/uploads/2022/06/2022-05-nar-de-blaser-1.pdf#page=3) at SEK 60 million with combined annual rents of SEK 2.216 million. That gives 27.08 times annual rent. It is an old asking price. We have no confirmed sale price for that listing.

## Inference and checks

We fit unweighted ordinary least squares with an intercept. The pooled regression treats each accepted company-year as one point. The separate 2025 regression has one point per company. The [regression file](results/regressions.csv) reports slopes per unit on the horizontal axis, intercepts, sample sizes, R², standard errors and two-sided p-values for a zero slope. Debt size is in SEK million. The log model uses base two, so a one-unit change means doubling the debt. LTV is in percentage points.

- `p_iid` treats rows as independent with constant error variance. The graphs show this test.
- `p_cluster` allows different error variances and dependence within each known parent group. Each company without a recorded parent forms its own cluster. We use a finite-sample correction and a t distribution with the number of clusters minus one degrees of freedom. `low95` and `high95` give the corresponding interval for the slope. The main samples have 160 and 116 clusters.
- The [histograms](figures/distributions.png) give each company equal weight. We average each annual ratio over the accepted years. Of 195 companies, 71 have three usable years, 65 have two and 59 have one.

The [sensitivity file](results/sensitivity.csv) changes one assumption or set of rules at a time. The broad screen allows 0.5–25× debt and 0–100% EBITDA margin. It keeps the interest screen and skips rules 4–6. The tight screen uses 2–15× and 20–75% with the other rules unchanged. A third test removes the rate limits while requiring positive interest. Separate tests restrict the sample to direct property figures, complete three-year histories, companies without known parents or smaller debts. The book ROE check sets a minimum closing equity ratio of 5% because a small denominator can generate extreme returns.

The extra checks remove rows flagged for source differences. They also remove rows where the absolute size of group transfers, net other operating items or unexplained financial items exceeds 10% of revenue, or where the EBITDA margin is more than 20 points from the company's median. Financial items here equal earnings after finance less operating profit, plus interest expense less reported interest income. The remaining 202 accounts give a surplus slope of −2.46 points. Missing supplementary fields still count as unknown. See `additional_checks` for the flags.

A model with closing-year indicators gives a slope of −2.40 points. For a separate comparison we subtract the previous year's ratio from the current ratio for both variables, using consecutive accepted years within a company. We find −2.48 points across 194 changes, with a clustered 95% interval of −5.37 to +0.41. Differencing removes stable company traits. Refinancing and other changes can still affect both sides.

These are descriptive tests. Repeated observations, common market shocks, selection on the tested ratios and the use of estimated property values all matter. P-values hold the selected sample and the valuation formula fixed. There is no adjustment for multiple tests. Debt and interest appear inside the surplus formula, and estimated value appears on both axes in the property comparison. Neither regression identifies the effect of borrowing more.
