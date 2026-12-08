# ARAD ČNB jako zdroj Competitive Intelligence: skripty a data

Replikační balíček k práci *Databáze ARAD České národní banky jako zdroj Competitive Intelligence v českém bankovním sektoru* (Martin Kubánek, VŠE, 2026).

Obsahuje skripty, které stáhnou časové řady z oficiálního ARAD-REST-API České národní banky a z ECB Data Portal, vykreslí čtyři grafy a porovnají oba zdroje. Přiložená data jsou ve stavu z listopadu 2026.

## Obsah

| Cesta | Obsah |
|---|---|
| `scripts/series.py` | Seznam řad (kódy ARAD a klíč ECB) a počátek období |
| `scripts/sources.py` | Klienti pro ARAD-REST-API v1 a ECB SDMX REST |
| `scripts/fetch.py` | Stažení řad do `data/` a protokol stahování |
| `scripts/figures.py` | Grafy F1–F4 a kontrola shody ARAD a ECB |
| `data/arad.csv` | 14 řad z ARADu, měsíčně od ledna 2016 (sloupce `code`, `period`, `value`) |
| `data/ecb.csv` | Kontrolní řada z ECB (sazba nových spotřebitelských úvěrů, od srpna 2017) |
| `data/fetch_log.csv` | Čas stažení, počet řad a pozorování, doba volání |
| `data/F3_podily_skupin.csv` | Podíly skupin bank na klientských úvěrech (podklad grafu F3) |
| `data/kontrola_arad_ecb.csv` | Rozdíl ARAD a ECB po měsících |
| `data/D5_fio_rucni_sber.csv` | Ručně sebrané údaje Fio banky k 31. 12. 2025, u každého zdroj a strana nebo list |
| `figures/` | Grafy F1–F4 (PNG) |

## Testovací dotazy a řady

| Dotaz | Řady |
|---|---|
| D1 Velikost trhu spotřebitelských úvěrů | `SMV7M1071011`, `SUCM101411XXX104101` |
| D2 Cenová hladina | `SMIRNOOBUVMIRS304CZK011111`, `SMIRNOOBVKMIRS405CZK1`; kontrola ECB `MIR/M.CZ.B.A2B.A.R.A.2250.CZK.N` |
| D3 Struktura konkurence | `SUCM1001{51,31,21,61}XXX101101`, `SVKM01001{51,31,21}XXX01`, `SHHIOBM03` |
| D4 Rizikovost segmentu | `SUCM101411XXX804201`, `SUCM101411XXX805201` |
| D5 Konkrétní banka | V ARADu nejsou data za jednotlivé banky, proto ruční sběr z výroční zprávy a povinně uveřejňovaných informací |

Popisy řad jsou v `scripts/series.py`.

## Jak analýzu zopakovat

Potřebujete [uv](https://docs.astral.sh/uv/) a Python 3.12 nebo novější.

1. Zaregistrujte se v [ARADu](https://www.cnb.cz/arad/) a v menu uživatele vytvořte klíč: *Správa API klíčů* → *Přidat nový*.
2. Zkopírujte `.env.example` do `.env` a vložte klíč za `ARAD_API_KEY=`. Soubor `.env` je v `.gitignore`.
3. `uv run scripts/fetch.py` stáhne řady do `data/arad.csv` a `data/ecb.csv`. ECB klíč nevyžaduje.
4. `uv run scripts/figures.py` vytvoří grafy a oba odvozené soubory v `data/`.

Bez klíče lze spustit jen krok 4 nad přiloženými daty. Nové stažení vrátí delší řady a ČNB může starší hodnoty revidovat, takže se čísla mohou od přiložených lišit.

## Poznámky k datům

- Služba `/data` vrací peněžní řady v Kč, webová aplikace ARAD je zobrazuje v mil. Kč. Graf F1 proto dělí hodnoty 10⁹ a uvádí mld. Kč.
- Odpověď API je v kódování CP1250, oddělená středníkem, datum má tvar RRRRMMDD.
- Zařazení bank do skupin podle velikosti ČNB reviduje na začátku roku. V lednu 2022 je proto v řadách D3 skok mezi malými a středními bankami, součet se nemění.
- Skripty používají jen oficiální API. Pravidla ARADu zakazují strojové vytěžování webové aplikace.

## Zdroje dat

- Česká národní banka, databáze časových řad ARAD: https://www.cnb.cz/arad/
- European Central Bank, ECB Data Portal: https://data.ecb.europa.eu/
- Fio banka, a.s., výroční zpráva 2025 a povinně uveřejňované informace (odkazy v `data/D5_fio_rucni_sber.csv`)

Při dalším použití dat uvádějte původní zdroj. Všechna data jsou veřejná.
