"""Bygg den självständiga rapporten med Python 3.10+ och standardbiblioteket."""
import json
from collections import Counter, defaultdict
from pathlib import Path
from statistics import correlation, mean, median

ROOT = Path(__file__).resolve().parent
LIMIT = 1_500_000


def load(file):
    return json.loads((ROOT / "data" / file).read_text(encoding="utf-8"))


def ratio(a, b):
    return a / b if a is not None and b is not None and b > 0 else None


def metrics(row, previous=None):
    """Alla belopp i kronor. Positiv nämnare krävs för jämförbara kvoter."""
    b = row.copy()
    revenue, debt, short, equity, assets, interest = (
        b.get(k) for k in ("oms", "lang", "kort", "ek", "tillg", "ranta")
    )
    b["total"] = debt + short if None not in (debt, short) else b.get("sumDebt")
    b["ebitda"] = None
    if b.get("ebit") is not None and b.get("avskr") is not None:
        b["ebitda"] = b["ebit"] + b["avskr"]
    b["marginal"] = ratio(b["ebitda"], revenue)
    b["ebitda_tillg"] = ratio(b["ebitda"], assets)
    b["ebitmarginal"] = ratio(b.get("ebit"), revenue)
    b["belaning"] = ratio(debt, revenue)
    b["oms_skuld"] = ratio(revenue, debt) if revenue is not None and revenue >= 0 else None
    b["skuld_ek"] = ratio(b["total"], equity)
    b["lang_ek"] = ratio(debt, equity)
    b["lang_tillg"] = ratio(debt, assets)
    b["skuld_tillg"] = ratio(b["total"], assets)
    b["ranta_skuld"] = ratio(interest, debt)
    b["ranta_total"] = ratio(interest, b["total"])
    b["total_oms"] = ratio(b["total"], revenue)
    b["roe"] = None
    if previous and (previous.get("ek") or 0) > 0 and (equity or 0) > 0:
        year, month = (int(t) for t in b["period"].split("-"))
        py, pm = (int(t) for t in previous["period"].split("-"))
        if 12 * (year - py) + month - pm == b.get("manader", 12):
            b["ingaende_ek"] = previous["ek"]
            b["roe"] = ratio(b.get("resultat"), (previous["ek"] + equity) / 2)
    return b


def ranks(values):
    positions = defaultdict(list)
    for i, value in enumerate(sorted(values)):
        positions[value].append(i)
    lookup = {value: mean(idx) for value, idx in positions.items()}
    return [lookup[v] for v in values]


def association(rows, x="belaning", y="marginal"):
    pairs = [(r[x], r[y]) for r in rows if r.get(x) is not None and r.get(y) is not None]
    if len(pairs) < 2:
        return {"n": len(pairs)}
    xs, ys = zip(*pairs)
    if len(set(xs)) < 2 or len(set(ys)) < 2:
        return {"n": len(pairs)}
    return dict(n=len(pairs), pearson=correlation(xs, ys),
                spearman=correlation(ranks(xs), ranks(ys)),
                x_medel=mean(xs), x_median=median(xs), y_medel=mean(ys), y_median=median(ys))


def calculate(companies):
    for c in companies:
        rows = c["bok"]
        if c.get("osaker"):
            c["status"] = "Osäker identitet"
        elif c.get("finans"):
            c["status"] = "Bank eller försäkring"
        elif not rows or rows[0].get("oms") is None:
            c["status"] = "Omsättning saknas"
        elif rows[0]["oms"] <= LIMIT:
            c["status"] = "Högst 1,5 mkr"
        else:
            c["status"] = "Ingår"
        c["bok"] = [metrics(row, prev) for row, prev in zip(rows[:3], rows[1:] + [None])]
    return companies


def group_medians(rows):
    groups = defaultdict(list)
    for b in rows:
        if b.get("marginal") is not None and b.get("belaning") is not None:
            groups[b["grupp"]].append(b)
    return [{k: median(r[k] for r in g) for k in ("belaning", "marginal")} for g in groups.values()]


def distribution(rows):
    summary = {}
    for key in ("oms", "tillg", "ebit", "avskr", "ebitda", "resultat", "ek", "lang", "kort",
                "total", "ranta", "marginal", "belaning", "oms_skuld", "skuld_ek", "lang_tillg",
                "skuld_tillg", "ranta_skuld", "ranta_total", "roe", "ebitda_tillg"):
        obs = [b[key] for b in rows if b.get(key) is not None]
        if obs:
            summary[key] = dict(n=len(obs), medel=mean(obs), median=median(obs))
    return summary


def summarize(companies):
    included = [c for c in companies if c["status"] == "Ingår"]
    rows = [dict(b, org=c["org"], grupp=c.get("koncern") or c["org"], sni=c.get("sni"), nr=i)
            for c in included for i, b in enumerate(c["bok"])]
    latest = [b for b in rows if b["nr"] == 0]
    complete = Counter(b["org"] for b in rows if b.get("marginal") is not None and b.get("belaning") is not None)
    active = {c["org"] for c in included if c["registerstatus"] == "aktiv"}
    comparisons = {
        "aktiva": [b for b in latest if b["org"] in active],
        "bostader": [b for b in latest if b["sni"] == "68201"],
        "utan_balansberakningar": [b for b in latest if not b.get("balansnoll") and not b.get("rest")],
        "senaste": latest,
        "enbart_12_man": [b for b in latest if b.get("manader") == 12],
        "positiv_avskrivning": [b for b in latest if b.get("avskr", 0) > 0],
        "utan_uppskattade_skulder": [b for b in latest if not b.get("rest") and not b.get("diff")],
        "fastighetsbransch": [b for b in latest if (b["sni"] or "").startswith("68")],
        "utan_yttre_1_procent": [],
        "koncernmedianer": group_medians(latest),
        "bolagsmedianer_tre_ar": group_medians([dict(b, grupp=b["org"]) for b in rows if complete[b["org"]] == 3]),
    }
    paired = sorted([b for b in latest if b.get("marginal") is not None and
                     b.get("belaning") is not None], key=lambda b: b["marginal"])
    cut = len(paired) // 100
    comparisons["utan_yttre_1_procent"] = paired[cut:-cut] if cut else paired
    years = sorted({b["period"][:4] for b in rows})
    for year in years:
        # Keep the last filing only if two fiscal periods end in the same year.
        by_org = {b["org"]: b for b in reversed(rows) if b["period"].startswith(year)}
        comparisons[year] = list(by_org.values())
    changes = []
    for c in included:
        if complete[c["org"]] == 3 and all(b.get("manader") == 12 for b in c["bok"]):
            first, _, last = reversed(c["bok"])
            changes.append({k: last[k] - first[k] for k in ("belaning", "marginal", "lang_tillg", "lang")
                            if first.get(k) is not None and last.get(k) is not None})
    result = {
        "urval": Counter(c["status"] for c in companies),
        "senaste_period": Counter(b["period"][:4] for b in latest),
        "antal_bokslut": len(rows),
        "samband": {key: association(val) for key, val in comparisons.items()},
        "alternativ": {k: association(latest, k) for k in
                       ("skuld_ek", "lang_tillg", "skuld_tillg", "total_oms", "oms_skuld")},
        "roe": association(latest, "belaning", "roe"),
        "marginal_samma_bolag": association([b for b in paired if b["roe"] is not None]),
        "roe_samma_bolag": association(paired, "belaning", "roe"),
        "ebitda_tillg": association(latest, "belaning", "ebitda_tillg"),
        "bada_genom_tillgangar": association(latest, "lang_tillg", "ebitda_tillg"),
        "roe_skuld_ek": association(latest, "skuld_ek", "roe"),
        "roe_lang_tillg": association(latest, "lang_tillg", "roe"),
        "forandring_forsta_sista": association(changes),
        "forandring_lang_tillg": association(changes, "lang_tillg"),
        "forandring_lang": association(changes, "lang"),
        "nyckeltal": distribution(latest),
        "nyckeltal_per_ar": {y: distribution(comparisons[y]) for y in years},
        "antal_tre_ar": sum(len(c["bok"]) == 3 for c in included),
        "tackning_bokslut": {k: v["n"] for k, v in distribution(rows).items()},
        "grupper": [],
    }
    for label, lo, hi in [("0", -1, 0), ("0–3", 0, 3), ("3–6", 3, 6), ("6–9", 6, 9), (">9", 9, float("inf"))]:
        margins = [b["marginal"] for b in paired if lo < b["belaning"] <= hi]
        if margins:
            result["grupper"].append(dict(intervall=label, n=len(margins),
                                         medel=mean(margins), median=median(margins)))
    return result


def build():
    companies = calculate(load("bolag.json"))
    stats = summarize(companies)
    data = {"companies": companies, "stats": stats, "screen": load("urval.json")}
    payload = json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")).replace("</", "<\\/")
    html = (ROOT / "rapportmall.html").read_text(encoding="utf-8")
    (ROOT / "rapport.html").write_text(html.replace("/*DATA*/", payload), encoding="utf-8")
    (ROOT / "data" / "sammanfattning.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(stats["urval"], stats["samband"]["senaste"])


if __name__ == "__main__":
    build()
