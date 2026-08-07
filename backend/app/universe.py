"""NSE screening universe with policy-theme tags.

Universe membership is the input set only — outputs are computed live
from shareholding + fundamentals and will change as data updates.
"""

from __future__ import annotations

from .models import ThemeId

# symbol, name, sector, theme (policy alignment tag)
NSE_UNIVERSE: list[dict[str, str]] = [
    # Defence / aerospace
    {"symbol": "BEL", "name": "Bharat Electronics", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "HAL", "name": "Hindustan Aeronautics", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "MAZDOCK", "name": "Mazagon Dock", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "BDL", "name": "Bharat Dynamics", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "COCHINSHIP", "name": "Cochin Shipyard", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "DATAPATTNS", "name": "Data Patterns (India)", "sector": "Defence Electronics", "theme": ThemeId.DEFENCE.value},
    {"symbol": "ZENTEC", "name": "Zen Technologies", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "AVANTEL", "name": "Avantel", "sector": "Defence Communications", "theme": ThemeId.DEFENCE.value},
    {"symbol": "APOLLO", "name": "Apollo Micro Systems", "sector": "Defence Electronics", "theme": ThemeId.DEFENCE.value},
    {"symbol": "GRSE", "name": "Garden Reach Shipbuilders", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    {"symbol": "PARAS", "name": "Paras Defence", "sector": "Defence", "theme": ThemeId.DEFENCE.value},
    # Power / energy infra / renewables
    {"symbol": "KEI", "name": "KEI Industries", "sector": "Cables", "theme": ThemeId.POWER.value},
    {"symbol": "POLYCAB", "name": "Polycab India", "sector": "Cables", "theme": ThemeId.POWER.value},
    {"symbol": "SHAKTIPUMP", "name": "Shakti Pumps (India)", "sector": "Solar Pumps", "theme": ThemeId.POWER.value},
    {"symbol": "POWERINDIA", "name": "Hitachi Energy India", "sector": "Power Equipment", "theme": ThemeId.POWER.value},
    {"symbol": "CGPOWER", "name": "CG Power", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "SIEMENS", "name": "Siemens India", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "ABB", "name": "ABB India", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "HAVELLS", "name": "Havells India", "sector": "Consumer Durables", "theme": ThemeId.POWER.value},
    {"symbol": "POWERGRID", "name": "Power Grid", "sector": "Power", "theme": ThemeId.POWER.value},
    {"symbol": "NTPC", "name": "NTPC", "sector": "Power", "theme": ThemeId.POWER.value},
    {"symbol": "TATAPOWER", "name": "Tata Power", "sector": "Power", "theme": ThemeId.POWER.value},
    {"symbol": "TORNTPOWER", "name": "Torrent Power", "sector": "Power", "theme": ThemeId.POWER.value},
    {"symbol": "NHPC", "name": "NHPC", "sector": "Power", "theme": ThemeId.POWER.value},
    {"symbol": "SUZLON", "name": "Suzlon Energy", "sector": "Renewables", "theme": ThemeId.POWER.value},
    {"symbol": "INOXWIND", "name": "Inox Wind", "sector": "Renewables", "theme": ThemeId.POWER.value},
    {"symbol": "WAAREEENER", "name": "Waaree Energies", "sector": "Renewables", "theme": ThemeId.POWER.value},
    {"symbol": "FINCABLES", "name": "Finolex Cables", "sector": "Cables", "theme": ThemeId.POWER.value},
    {"symbol": "RRKABEL", "name": "RR Kabel", "sector": "Cables", "theme": ThemeId.POWER.value},
    # Electronics / EMS / PLI
    {"symbol": "KAYNES", "name": "Kaynes Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "DIXON", "name": "Dixon Technologies", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "SYRMA", "name": "Syrma SGS Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "KAYNES", "name": "Kaynes Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "KARCELL", "name": "Kaynes / skip", "sector": "EMS", "theme": ThemeId.EMS.value},  # placeholder removed below
    {"symbol": "PGEL", "name": "PG Electroplast", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "AMBER", "name": "Amber Enterprises", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "AVALON", "name": "Avalon Technologies", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "KAYNES", "name": "Kaynes Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "ELGIEQUIP", "name": "Elgi Equipments", "sector": "Capital Goods", "theme": ThemeId.EMS.value},
    {"symbol": "KAYNES", "name": "Kaynes Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    # Specialty chemicals / battery materials
    {"symbol": "HSCL", "name": "Himadri Speciality Chemical", "sector": "Specialty Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "TATVA", "name": "Tatva Chintan Pharma Chem", "sector": "Specialty Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "CLEAN", "name": "Clean Science and Technology", "sector": "Specialty Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "SRF", "name": "SRF", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "PIIND", "name": "PI Industries", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "DEEPAKNTR", "name": "Deepak Nitrite", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "NAVINFLUOR", "name": "Navin Fluorine", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "AARTIIND", "name": "Aarti Industries", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "VINATIORGA", "name": "Vinati Organics", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "ALKYLAMINE", "name": "Alkyl Amines", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "ANURAS", "name": "Anupam Rasayan", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "ROSSARI", "name": "Rossari Biotech", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    # Digital / export / selective auto
    {"symbol": "BLSE", "name": "BLS E-Services", "sector": "Digital Services", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "WELSPUNLIV", "name": "Welspun Living", "sector": "Textiles", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "GABRIEL", "name": "Gabriel India", "sector": "Auto Ancillary", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "SONACOMS", "name": "Sona BLW Precision", "sector": "Auto Ancillary", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "MOTHERSON", "name": "Samvardhana Motherson", "sector": "Auto Ancillary", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "BOSCHLTD", "name": "Bosch", "sector": "Auto Ancillary", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "TIINDIA", "name": "Tube Investments", "sector": "Engineering", "theme": ThemeId.AUTO_ANCILLARY.value},
    # Broader quality / infra compounders often in policy spend path
    {"symbol": "LT", "name": "Larsen & Toubro", "sector": "Infrastructure", "theme": ThemeId.POWER.value},
    {"symbol": "BHEL", "name": "BHEL", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "THERMAX", "name": "Thermax", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "KIRLOSENG", "name": "Kirloskar Oil Engines", "sector": "Capital Goods", "theme": ThemeId.POWER.value},
    {"symbol": "CUMMINSIND", "name": "Cummins India", "sector": "Engineering", "theme": ThemeId.POWER.value},
    {"symbol": "ASTRAL", "name": "Astral", "sector": "Pipes", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "APLAPOLLO", "name": "APL Apollo Tubes", "sector": "Steel Products", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "SUPREMEIND", "name": "Supreme Industries", "sector": "Plastics", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "PIDILITIND", "name": "Pidilite Industries", "sector": "Chemicals", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "VOLTAS", "name": "Voltas", "sector": "Consumer Durables", "theme": ThemeId.EMS.value},
    {"symbol": "BLUESTARCO", "name": "Blue Star", "sector": "Consumer Durables", "theme": ThemeId.EMS.value},
    {"symbol": "KAYNES", "name": "Kaynes Technology", "sector": "EMS", "theme": ThemeId.EMS.value},
    {"symbol": "KFINTECH", "name": "KFin Technologies", "sector": "Financial Services", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "CAMS", "name": "Computer Age Management", "sector": "Financial Services", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "IRCTC", "name": "IRCTC", "sector": "Travel", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "AFFLE", "name": "Affle India", "sector": "Internet", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "PERSISTENT", "name": "Persistent Systems", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "KPITTECH", "name": "KPIT Technologies", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "TATAELXSI", "name": "Tata Elxsi", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "COFORGE", "name": "Coforge", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "HCLTECH", "name": "HCL Technologies", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "INFY", "name": "Infosys", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "TCS", "name": "Tata Consultancy Services", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "RELIANCE", "name": "Reliance Industries", "sector": "Energy", "theme": ThemeId.POWER.value},
    {"symbol": "HDFCBANK", "name": "HDFC Bank", "sector": "Banking", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "ICICIBANK", "name": "ICICI Bank", "sector": "Banking", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "SBIN", "name": "State Bank of India", "sector": "Banking", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "BAJFINANCE", "name": "Bajaj Finance", "sector": "NBFC", "theme": ThemeId.DIGITAL_GOV.value},
    {"symbol": "SUNPHARMA", "name": "Sun Pharma", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "DIVISLAB", "name": "Divi's Laboratories", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "CIPLA", "name": "Cipla", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "DRREDDY", "name": "Dr Reddy's Labs", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "AUROPHARMA", "name": "Aurobindo Pharma", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "LUPIN", "name": "Lupin", "sector": "Pharma", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "MARUTI", "name": "Maruti Suzuki", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "M&M", "name": "Mahindra & Mahindra", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "TMPV", "name": "Tata Motors Passenger Vehicles", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "TVSMOTOR", "name": "TVS Motor", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "EICHERMOT", "name": "Eicher Motors", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "ASHOKLEY", "name": "Ashok Leyland", "sector": "Auto", "theme": ThemeId.AUTO_ANCILLARY.value},
    {"symbol": "ULTRACEMCO", "name": "UltraTech Cement", "sector": "Cement", "theme": ThemeId.POWER.value},
    {"symbol": "AMBUJACEM", "name": "Ambuja Cements", "sector": "Cement", "theme": ThemeId.POWER.value},
    {"symbol": "HINDALCO", "name": "Hindalco", "sector": "Metals", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "JSWSTEEL", "name": "JSW Steel", "sector": "Metals", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "TATASTEEL", "name": "Tata Steel", "sector": "Metals", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "VEDL", "name": "Vedanta", "sector": "Metals", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "ADANIENT", "name": "Adani Enterprises", "sector": "Conglomerate", "theme": ThemeId.POWER.value},
    {"symbol": "ADANIPORTS", "name": "Adani Ports", "sector": "Infrastructure", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "TRENT", "name": "Trent", "sector": "Retail", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "DMART", "name": "Avenue Supermarts", "sector": "Retail", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "TITAN", "name": "Titan Company", "sector": "Consumer", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "ASIANPAINT", "name": "Asian Paints", "sector": "Consumer", "theme": ThemeId.SPECIALTY_CHEM.value},
    {"symbol": "NESTLEIND", "name": "Nestle India", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "HINDUNILVR", "name": "Hindustan Unilever", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "ITC", "name": "ITC", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "BRITANNIA", "name": "Britannia Industries", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "GODREJCP", "name": "Godrej Consumer", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "DABUR", "name": "Dabur India", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "MARICO", "name": "Marico", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "COLPAL", "name": "Colgate-Palmolive", "sector": "FMCG", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "INDIGO", "name": "InterGlobe Aviation", "sector": "Aviation", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "INDHOTEL", "name": "Indian Hotels", "sector": "Hospitality", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "DELHIVERY", "name": "Delhivery", "sector": "Logistics", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "CONCOR", "name": "Container Corp", "sector": "Logistics", "theme": ThemeId.EXPORT_MFG.value},
    {"symbol": "OFSS", "name": "Oracle Financial Services", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "LTTS", "name": "L&T Technology Services", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "MPHASIS", "name": "Mphasis", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "TECHM", "name": "Tech Mahindra", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "WIPRO", "name": "Wipro", "sector": "IT", "theme": ThemeId.EMS.value},
    {"symbol": "PERSISTENT", "name": "Persistent Systems", "sector": "IT", "theme": ThemeId.EMS.value},  # LTIM ticker unstable
]

FINANCIAL_SECTORS = {"Banking", "NBFC", "Financials", "Financial Services", "Fintech"}

# Known major unresolved controversies — extend as needed. Empty = not auto-flagged.
RED_FLAG_SYMBOLS: set[str] = set()


def clean_universe() -> list[dict[str, str]]:
    """Deduplicate by symbol and drop placeholders."""
    seen: set[str] = set()
    out: list[dict[str, str]] = []
    skip = {"KARCELL"}
    for row in NSE_UNIVERSE:
        sym = row["symbol"].upper()
        if sym in skip or sym in seen:
            continue
        if "skip" in row.get("name", "").lower():
            continue
        seen.add(sym)
        out.append({**row, "symbol": sym})
    return out


UNIVERSE = clean_universe()


def universe_size() -> int:
    return len(UNIVERSE)


def get_meta(symbol: str) -> dict[str, str] | None:
    key = symbol.upper()
    for row in UNIVERSE:
        if row["symbol"] == key:
            return row
    return None
