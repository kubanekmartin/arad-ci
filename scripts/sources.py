"""Klienti pro ARAD-REST-API (ČNB) a ECB Data Portal.

ARAD: dokumentace https://www.cnb.cz/docs/arad20/dokumentace/arad_rest_api_cs.pdf
Klíč se čte z proměnné prostředí ARAD_API_KEY (soubor .env, není v gitu).
Pravidla ARAD zakazují scraping webové aplikace, proto jen oficiální v1 API.
"""

import io
import os

import pandas as pd
import requests

ARAD_URL = "https://www.cnb.cz/aradb/api/v1/data"
ECB_URL = "https://data-api.ecb.europa.eu/service/data/{flow_key}"


def fetch_arad(codes: list[str], period_from: str) -> tuple[pd.DataFrame, str]:
    """Vrátí (tabulka code/period/value, surová odpověď)."""
    key = os.environ.get("ARAD_API_KEY")
    if not key:
        raise SystemExit(
            "Chybí ARAD_API_KEY. Vytvoř klíč v ARAD (Správa API klíčů) a ulož ho do .env."
        )
    params = {
        "indicator_id_list": ",".join(codes),
        "period_from": period_from,
        "decimal_separator": "point",
        "delimiter": "semicolon",
        "period_sort": "asc",
        "lang": "cs",
        "api_key": key,
    }
    r = requests.get(ARAD_URL, params=params, timeout=120)
    if r.status_code != 200:
        # Chybová odpověď je JSON bez klíče; URL s klíčem nikdy nevypisujeme.
        raise SystemExit(f"ARAD vrátil HTTP {r.status_code}: {r.text[:300]}")
    raw = r.content.decode("cp1250")
    df = pd.read_csv(io.StringIO(raw), sep=";")
    df.columns = [c.strip().lower() for c in df.columns]
    df = df.rename(columns={"indicator_id": "code"})
    df["period"] = pd.to_datetime(df["period"].astype(str), format="%Y%m%d")
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    return df[["code", "period", "value"]], raw


def fetch_ecb(flow_key: str, start: str) -> tuple[pd.DataFrame, str]:
    """ECB SDMX REST, CSV výstup, bez registrace."""
    url = ECB_URL.format(flow_key=flow_key)
    r = requests.get(
        url, params={"startPeriod": start, "format": "csvdata"}, timeout=60
    )
    r.raise_for_status()
    df = pd.read_csv(io.StringIO(r.text))
    out = pd.DataFrame(
        {
            "code": flow_key,
            "period": pd.to_datetime(df["TIME_PERIOD"]) + pd.offsets.MonthEnd(0),
            "value": pd.to_numeric(df["OBS_VALUE"], errors="coerce"),
        }
    )
    return out, r.text
