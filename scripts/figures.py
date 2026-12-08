"""Vytvoří grafy F1–F4 z data/arad.csv a kontrolu ARAD vs. ECB.

Spuštění:  uv run scripts/figures.py   (po uv run scripts/fetch.py)
Výstupy:   figures/F1_*.png … F4_*.png, data/kontrola_arad_ecb.csv
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd
from series import ARAD, ECB

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
FIG = ROOT / "figures"

# Kategorická paleta (validovaná, světlý režim), pevné pořadí slotů.
C = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3df"
SOURCE = "Zdroj: ČNB ARAD, vlastní zpracování"

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 10,
        "axes.edgecolor": GRID,
        "axes.labelcolor": INK2,
        "axes.titlecolor": INK,
        "axes.titlesize": 12,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": INK2,
        "ytick.color": INK2,
        "lines.linewidth": 2,
        "legend.frameon": False,
        "savefig.dpi": 200,
        "figure.facecolor": "#ffffff",
    }
)


def series(df: pd.DataFrame, code: str) -> pd.Series:
    s = df[df["code"] == code].set_index("period")["value"].sort_index()
    if s.empty:
        raise SystemExit(f"V data/arad.csv chybí řada {code}. Spusť nejdřív fetch.py.")
    return s


def finish(fig, ax, name: str, codes: list[str]) -> None:
    fig.text(0.01, 0.01, f"{SOURCE}; řady: {', '.join(codes)}", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(FIG / f"{name}.png")
    plt.close(fig)
    print("uloženo", FIG / f"{name}.png")


def label_end(ax, s: pd.Series, text: str, color: str, dy: float = 0) -> None:
    ax.annotate(
        f"{text} {s.iloc[-1]:.2f}".replace(".", ","),
        (s.index[-1], s.iloc[-1]),
        xytext=(6, dy),
        textcoords="offset points",
        va="center",
        fontsize=9,
        color=INK,
    )
    ax.plot(s.index[-1], s.iloc[-1], "o", ms=5, color=color, mec="#ffffff", mew=1.5)


def f1_market_size(df):
    code = "SMV7M1071011"
    s = series(df, code) / 1e9  # API vrací Kč -> mld. Kč
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(s.index, s.values, color=C[0])
    ax.set_title("D1 Stav úvěrů domácnostem na spotřebu (MFI)")
    ax.set_ylabel("mld. Kč")
    ax.set_ylim(bottom=0)
    growth = (s.iloc[-1] / s.iloc[0] - 1) * 100
    ax.annotate(
        f"{s.index[-1]:%m/%Y}: {s.iloc[-1]:,.0f} mld. Kč\nzměna od {s.index[0]:%m/%Y}: {growth:+.0f} %".replace(
            ",", " "
        ),
        (0.02, 0.95),
        xycoords="axes fraction",
        va="top",
        ha="left",
        fontsize=9,
        color=INK,
    )
    finish(fig, ax, "F1_trh_spotrebitelskych_uveru", [code])


def f2_rates(df):
    loan, dep = "SMIRNOOBUVMIRS304CZK011111", "SMIRNOOBVKMIRS405CZK1"
    sl, sd = series(df, loan), series(df, dep)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(sl.index, sl.values, color=C[0], label="Nové spotřebitelské úvěry")
    ax.plot(sd.index, sd.values, color=C[1], label="Nové úsporné vklady domácností")
    ax.fill_between(
        sl.index, sd.reindex(sl.index).values, sl.values, color=C[0], alpha=0.08, lw=0
    )
    label_end(ax, sl, "", C[0])
    label_end(ax, sd, "", C[1])
    ax.set_title("D2 Úrokové sazby nových obchodů a jejich rozpětí")
    ax.set_ylabel("% p. a.")
    ax.yaxis.set_major_formatter(mtick.FuncFormatter(lambda v, _: f"{v:.0f}"))
    ax.set_ylim(bottom=0)
    ax.legend(loc="center left")
    finish(fig, ax, "F2_sazby_a_rozpeti", [loan, dep])


def f3_structure(df):
    groups = [
        ("SUCM100151XXX101101", "Velké banky"),
        ("SUCM100131XXX101101", "Střední banky"),
        ("SUCM100121XXX101101", "Malé banky"),
        ("SUCM100161XXX101101", "Pobočky zahr. bank"),
    ]
    wide = pd.concat({name: series(df, code) for code, name in groups}, axis=1)
    dec = wide[wide.index.month == 12]
    last = wide.iloc[[-1]]
    yearly = pd.concat([dec, last]) if last.index[0].month != 12 else dec
    share = yearly.div(yearly.sum(axis=1), axis=0) * 100
    labels = [f"{d:%Y}" if d.month == 12 else f"{d:%m/%Y}" for d in share.index]

    fig, ax = plt.subplots(figsize=(8, 4.2))
    bottom = pd.Series(0.0, index=share.index)
    for i, (_, name) in enumerate(groups):
        ax.bar(
            labels,
            share[name],
            bottom=bottom,
            color=C[i],
            width=0.7,
            label=name,
            edgecolor="#ffffff",
            linewidth=1,
        )
        bottom += share[name]
    for x, v in zip(labels, share.iloc[:, 0]):
        ax.text(
            x, v / 2, f"{v:.0f}", ha="center", va="center", fontsize=8, color="#ffffff"
        )
    ax.set_title("D3 Podíl skupin bank na klientských úvěrech")
    ax.set_ylabel("%")
    ax.set_ylim(0, 108)
    ax.set_yticks(range(0, 101, 20))
    if "2021" in labels and "2022" in labels:
        x = labels.index("2021") + 0.5
        ax.axvline(x, color=INK2, lw=0.8, ls="--")
        ax.text(
            x + 0.1,
            104,
            "01/2022: přeřazení banky mezi skupinami",
            fontsize=8,
            color=INK2,
            va="center",
        )
    ax.legend(ncol=4, loc="upper center", bbox_to_anchor=(0.5, -0.08), fontsize=8)
    ax.grid(False)
    ax.tick_params(axis="x", labelsize=8)
    finish(fig, ax, "F3_struktura_skupin_bank", [c for c, _ in groups])
    share.round(2).to_csv(DATA / "F3_podily_skupin.csv")


def f4_npl(df):
    cons, hous = "SUCM101411XXX804201", "SUCM101411XXX805201"
    sc, sh = series(df, cons), series(df, hous)
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(sc.index, sc.values, color=C[0], label="Spotřebitelské úvěry")
    ax.plot(sh.index, sh.values, color=C[1], label="Úvěry na bydlení")
    label_end(ax, sc, "", C[0])
    label_end(ax, sh, "", C[1])
    ax.set_title("D4 Podíl úvěrů v selhání na úvěrech obyvatelstvu")
    brk = pd.Timestamp("2018-01-01")
    ax.axvline(brk, color=INK2, lw=0.8, ls="--")
    ax.annotate(
        "2018: změna definice",
        (brk, 0.97),
        xycoords=("data", "axes fraction"),
        xytext=(5, 0),
        textcoords="offset points",
        va="top",
        fontsize=8,
        color=INK2,
    )
    ax.set_ylabel("%")
    ax.set_ylim(bottom=0)
    ax.legend(loc="upper right")
    finish(fig, ax, "F4_uvery_v_selhani", [cons, hous])


def check_ecb(df):
    """Shoda ARAD vs. ECB u sazby spotřebitelských úvěrů (kritérium spolehlivosti)."""
    ecb = pd.read_csv(DATA / "ecb.csv", parse_dates=["period"])
    flow = next(iter(ECB))
    a = series(df, "SMIRNOOBUVMIRS304CZK011111")
    a.index = a.index + pd.offsets.MonthEnd(0)
    e = ecb[ecb["code"] == flow].set_index("period")["value"]
    both = pd.concat({"arad": a, "ecb": e}, axis=1).dropna()
    both["rozdil"] = (both["arad"] - both["ecb"]).round(4)
    both.to_csv(DATA / "kontrola_arad_ecb.csv")
    print(
        f"ARAD vs ECB: {len(both)} společných měsíců, max |rozdíl| = {both['rozdil'].abs().max():.4f} p. b."
    )


def main() -> None:
    FIG.mkdir(exist_ok=True)
    df = pd.read_csv(DATA / "arad.csv", parse_dates=["period"])
    unknown = set(df["code"]) - set(ARAD)
    if unknown:
        print("Neočekávané řady:", unknown)
    f1_market_size(df)
    f2_rates(df)
    f3_structure(df)
    f4_npl(df)
    check_ecb(df)


if __name__ == "__main__":
    main()
