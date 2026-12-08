"""Stáhne všechny řady do data/ a zapíše protokol stahování.

Spuštění:  uv run scripts/fetch.py
Výstupy:   data/arad.csv, data/ecb.csv, data/fetch_log.csv, data/raw/* (surové odpovědi, mimo git)
"""

import time
from datetime import datetime
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from series import ARAD, ECB, PERIOD_FROM
from sources import fetch_arad, fetch_ecb

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RAW = DATA / "raw"


def main() -> None:
    load_dotenv(ROOT / ".env")
    RAW.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M")
    log = []

    t = time.perf_counter()
    ecb_frames = []
    for flow_key in ECB:
        df, raw = fetch_ecb(flow_key, PERIOD_FROM[:4] + "-" + PERIOD_FROM[4:6])
        (RAW / (flow_key.replace("/", "_") + ".csv")).write_text(raw, encoding="utf-8")
        ecb_frames.append(df)
    ecb = pd.concat(ecb_frames)
    ecb.to_csv(DATA / "ecb.csv", index=False)
    log.append(("ECB", stamp, len(ECB), len(ecb), round(time.perf_counter() - t, 2)))

    t = time.perf_counter()
    arad, raw = fetch_arad(list(ARAD), PERIOD_FROM)
    (RAW / "arad.csv").write_text(raw, encoding="utf-8")
    arad.to_csv(DATA / "arad.csv", index=False)
    log.append(("ARAD", stamp, len(ARAD), len(arad), round(time.perf_counter() - t, 2)))

    missing = set(ARAD) - set(arad["code"])
    if missing:
        print("Řady bez dat (zkontroluj kódy):", ", ".join(sorted(missing)))

    pd.DataFrame(
        log, columns=["zdroj", "cas", "pocet_rad", "pocet_pozorovani", "sekundy"]
    ).to_csv(DATA / "fetch_log.csv", index=False)
    for code in ARAD:
        s = arad[arad["code"] == code]
        if len(s):
            print(
                f"{code:28s} {s.period.min():%Y-%m} až {s.period.max():%Y-%m}  poslední {s.value.iloc[-1]:,.2f}"
            )


if __name__ == "__main__":
    main()
