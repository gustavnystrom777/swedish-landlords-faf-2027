"""Print-ready paired panels. All points use their measured coordinates."""
import os
from pathlib import Path

os.environ.setdefault("MPLCONFIGDIR", str(Path(__file__).parent / "tmp" / "mpl"))
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FixedLocator

from analysis import ROOT, MODELS, SAMPLES, sample

PLOTS = ROOT / "figures"
STYLE = {
    "font.family": "DejaVu Serif", "font.size": 10, "mathtext.fontset": "dejavuserif",
    "axes.spines.right": False, "axes.spines.top": False, "axes.linewidth": .8,
    "xtick.labelsize": 9, "ytick.labelsize": 9, "axes.labelpad": 5,
    "axes.titleweight": "normal", "axes.titlesize": 11, "axes.axisbelow": True,
    "axes.unicode_minus": True, "savefig.facecolor": "white",
}
# File, x label, y label, x limits, y limits, x ticks, y ticks
PANELS = {
    "Interest vs debt": ("interest", "Long-term debt (SEK million)", "Implied rate (%)",
                         (-75, 3410), (0,10), [0,800,1600,2400,3200], range(0,11,2)),
    "Interest vs log debt": ("interest_log", "Long-term debt (SEK million, log scale)", "Implied rate (%)",
                             (1,12), (0,10), range(1,12,2), range(0,11,2)),
    "Surplus margin": ("surplus", "Long-term debt / revenue (×)", "Surplus / revenue (%)",
                       (0,18.3), (-60,90), range(0,19,3), range(-60,91,30)),
    "EBITDA margin": ("ebitda", "Long-term debt / revenue (×)", "EBITDA / revenue (%)",
                      (0,18.3), (0,90), range(0,19,3), range(0,91,15)),
    "Return on property equity": ("equity", "Estimated loan-to-value (%)", "Surplus / property equity (%)",
                                  (0,76), (-7.5,7.5), range(0,76,15), range(-6,7,2)),
}


def pretty_p(p):
    return "< 0.001" if p < .001 else f"= {p:.3f}"


def save(fig, name):
    PLOTS.mkdir(exist_ok=True)
    fig.savefig(PLOTS / (name + ".png"), dpi=230, metadata={"Software": "Matplotlib"})
    plt.close(fig)


def scatter(clean, fits, name):
    x, y = MODELS[name]
    file, xlabel, ylabel, xlim, ylim, xticks, yticks = PANELS[name]
    fig, axes = plt.subplots(1, 2, figsize=(9.4, 3.55))
    fig.subplots_adjust(left=.085, bottom=.26, top=.87, right=.985, wspace=.23)
    for ax, label in zip(axes, SAMPLES):
        s = sample(clean, label)
        fit = fits[(fits.model == name) & (fits["sample"] == label)].iloc[0]
        if not (s[x].between(*xlim).all() and s[y].between(*ylim).all()):
            raise ValueError(f"Data outside plot range in {name}")
        idx = s.id.eq(116)
        ax.scatter(s.loc[~idx,x], s.loc[~idx,y], s=10, linewidths=0, color="0.22", alpha=.46)
        xs = np.array([s[x].min(), s[x].max()])
        ax.plot(xs, fit.intercept+fit.beta*xs, color="black", lw=1.35)
        ax.scatter(s.loc[idx,x], s.loc[idx,y], s=32, linewidth=.55, edgecolors="white",
                   facecolors="#ce1010", zorder=5)
        ax.set(xlim=xlim, ylim=ylim, xlabel=xlabel)
        ax.set_xticks(xticks)
        ax.set_yticks(yticks)
        if x == "log_debt":
            ax.set_xticklabels([str(2**t) for t in xticks])
        ax.grid(axis="y", lw=.4, color=".85")
        if ylim[0]<0:
            ax.axhline(0, lw=.65, color=".48")
        ax.set_title(("All years" if label=="Pooled" else "2025") + f"   ($n={len(s)}$)", pad=7)
        beta = f"{fit.beta:.6f}" if x=="debt_m" else f"{fit.beta:.4f}"
        ax.text(.5, -.36, f"β = {beta}     p {pretty_p(fit.p_iid)}     R² = {fit.r2:.4f}".replace("-", "−"),
                ha="center", va="center", fontsize=9.6, transform=ax.transAxes)
    axes[0].set_ylabel(ylabel)
    save(fig, file)


def histograms(firms, annual):
    specs = [("rate","Implied rate (%)",np.arange(0,10.1,.5),np.arange(0,11,2)),
             ("debt_sales","Long-term debt / revenue (×)",np.arange(0,19),np.arange(0,19,3)),
             ("ebitda_margin","EBITDA margin (%)",np.arange(0,91,5),np.arange(0,91,15))]
    fig, axes = plt.subplots(3, 2, figsize=(9.4,8.35))
    fig.subplots_adjust(left=.075, right=.98, bottom=.076, top=.94, hspace=.64, wspace=.23)
    for i, (k,title,bins,ticks) in enumerate(specs):
        for j, (d,label) in enumerate([(firms,"Company averages"), (annual,"2025")]):
            ax = axes[i,j]
            v = d[k].dropna()
            counts = ax.hist(v, bins=bins, color=".80", edgecolor=".15", linewidth=.7)[0]
            assert sum(counts) == len(d)
            top = int(5*np.ceil((max(counts)+1)/5))
            ax.axvline(v.mean(), color="black", ls="--", lw=1.1)
            ax.set(xlim=(bins[0],bins[-1]), ylim=(0,top), xlabel=title)
            ax.xaxis.set_major_locator(FixedLocator(ticks))
            ax.yaxis.set_major_locator(FixedLocator(range(0,top+1,5 if top<=25 else 10)))
            if i==0:
                ax.set_title(f"{label}   ($n={len(d)}$)", pad=9)
            if j==0:
                ax.set_ylabel("Companies")
            ax.text(.98,.96, f"Mean {v.mean():.2f}\nMedian {v.median():.2f}", ha="right", va="top",
                    fontsize=9, transform=ax.transAxes)
    save(fig, "distributions")


def build(clean, firms, fits):
    with plt.rc_context(STYLE):
        for name in PANELS:
            scatter(clean, fits, name)
        histograms(firms, sample(clean, "2025"))


if __name__ == "__main__":
    import pandas as pd
    from analysis import OUT
    build(*(pd.read_csv(OUT / (f+".csv")) for f in ("company_years","company_means","regressions")))
