"""Řady pro testovací CI dotazy D1–D4. Popis řad je v README.md."""

PERIOD_FROM = "20160101"

# kód ARAD -> (dotaz, krátký popis, jednotka)
ARAD = {
    # D1 Velikost trhu spotřebitelských úvěrů
    "SMV7M1071011": ("D1", "Úvěry MFI domácnostem na spotřebu (stav)", "CZK"),
    "SUCM101411XXX104101": (
        "D1",
        "Spotřebitelské úvěry obyvatelstvu, banky (bez KTK, BÚ, karet)",
        "CZK",
    ),
    # D2 Cenová hladina
    "SMIRNOOBUVMIRS304CZK011111": ("D2", "Sazba nových spotřebitelských úvěrů", "%"),
    "SMIRNOOBVKMIRS405CZK1": ("D2", "Sazba nových úsporných vkladů domácností", "%"),
    # D3 Struktura konkurence podle skupin bank
    "SUCM100151XXX101101": ("D3", "Klientské úvěry – velké banky", "CZK"),
    "SUCM100131XXX101101": ("D3", "Klientské úvěry – střední banky", "CZK"),
    "SUCM100121XXX101101": ("D3", "Klientské úvěry – malé banky", "CZK"),
    "SUCM100161XXX101101": (
        "D3",
        "Klientské úvěry – pobočky zahraničních bank",
        "CZK",
    ),
    "SVKM0100151XXX01": ("D3", "Klientské vklady – velké banky", "CZK"),
    "SVKM0100131XXX01": ("D3", "Klientské vklady – střední banky", "CZK"),
    "SVKM0100121XXX01": ("D3", "Klientské vklady – malé banky", "CZK"),
    "SHHIOBM03": ("D3", "HHI spotřebitelských úvěrů", "index"),
    # D4 Rizikovost segmentu
    "SUCM101411XXX804201": ("D4", "Podíl úvěrů v selhání – spotřebitelské", "%"),
    "SUCM101411XXX805201": ("D4", "Podíl úvěrů v selhání – na bydlení", "%"),
}

# Kontrolní řada z ECB Data Portal (bez klíče) pro srovnání u D2.
ECB = {
    "MIR/M.CZ.B.A2B.A.R.A.2250.CZK.N": (
        "D2",
        "Sazba nových spotřebitelských úvěrů (ECB MIR)",
        "%",
    ),
}
