"""Research-backed Indian growth sectors for 1–3 year horizon (FY26–FY28).

Data synthesised from Union Budget 2026-27 (PIB), India Inc FY27 capex guidance,
KPMG Decoding Indian Economy FY2026, and sector investment reports. This module
is a research aid — not a prediction of returns.
"""

from __future__ import annotations

from typing import Any


# Government policy programmes that create structural demand
GOVERNMENT_POLICIES: list[dict[str, Any]] = [
    {
        "id": "pli",
        "name": "Production Linked Incentive (PLI)",
        "focus": "Electronics, pharma, specialty chemicals, solar, auto components",
        "why": "Rewards incremental domestic manufacturing; Phase-2 targeting high-performing verticals.",
    },
    {
        "id": "defence_indi",
        "name": "Defence Indigenisation / Aatmanirbhar",
        "focus": "Domestic capital acquisition, DPSUs, private defence OEMs",
        "why": "Budget 2026-27 MoD allocation ₹7.85 lakh Cr; capital acquisition ~₹1.85 lakh Cr with high domestic share.",
    },
    {
        "id": "ism2",
        "name": "India Semiconductor Mission 2.0",
        "focus": "Fab equipment, materials, full-stack IP, supply chains",
        "why": "Budget launched ISM 2.0 to deepen beyond assembly into materials and design.",
    },
    {
        "id": "ecms",
        "name": "Electronics Components Manufacturing Scheme",
        "focus": "EMS / components / PCB ecosystem",
        "why": "Outlay raised to ₹40,000 Cr after oversubscribed investment commitments.",
    },
    {
        "id": "data_centre",
        "name": "Data Centre / Cloud Tax Holiday",
        "focus": "Hyperscale DCs, power, cooling, land & connectivity",
        "why": "Tax holiday till 2047 for foreign cloud providers using Indian data centres (via Indian reseller).",
    },
    {
        "id": "capex",
        "name": "Public Capex Push",
        "focus": "Railways, roads, power T&D, logistics, urban infra",
        "why": "FY26-27 public capex proposed at ₹12.2 lakh Cr — multi-year infrastructure demand.",
    },
    {
        "id": "renewables",
        "name": "Renewable Energy + Storage Missions",
        "focus": "Solar, wind, FDRE, battery storage, green hydrogen",
        "why": "Private + PSU capex concentrating in power/RE; Equirus sees multi-trillion RE investment need by FY32.",
    },
    {
        "id": "gati",
        "name": "PM Gati Shakti / Logistics",
        "focus": "Multimodal logistics, warehousing, industrial real estate",
        "why": "Bank credit demand rising for warehouses, factories, and logistics parks.",
    },
    {
        "id": "rail",
        "name": "Railway Modernisation",
        "focus": "Rolling stock, electrification, signalling, IRFC financing",
        "why": "Sustained railway capex and private participation in coaches/components.",
    },
    {
        "id": "make_in_india",
        "name": "Make in India / China+1",
        "focus": "Export-oriented manufacturing, EMS, specialty chem, auto",
        "why": "Supply-chain diversification continues to favour India for selected verticals.",
    },
]


MACRO_SNAPSHOT: dict[str, Any] = {
    "horizon": "FY26–FY28 (1–3 years)",
    "thesis": (
        "India's near-term equity opportunity is concentrated where public policy, "
        "corporate capex, and structural demand intersect: defence, electronics, "
        "power/renewables, data infrastructure, and capital goods."
    ),
    "macro_points": [
        {
            "title": "Public capex remains elevated",
            "detail": "Union Budget 2026-27 proposed ₹12.2 lakh Cr public capital expenditure — continuing the infrastructure-led growth model.",
            "source": "Union Budget 2026-27 / PIB",
        },
        {
            "title": "Private capex rotating into energy & digital infra",
            "detail": "FY27 corporate investment plans show electricity/power share rising sharply; energy, defence and data centres lead large-group capex.",
            "source": "MOSPI private capex survey; Fortune India / Hindu BusinessLine FY27 capex coverage",
        },
        {
            "title": "Defence modernisation is budget-backed",
            "detail": "MoD allocation ₹7.85 lakh Cr (+~15%); capital outlay ~₹2.19 lakh Cr with ~₹1.85 lakh Cr for acquisitions — high domestic industry content.",
            "source": "MoD / PIB Defence Budget note FY26-27",
        },
        {
            "title": "Electronics & semiconductors deepened",
            "detail": "ECMS outlay raised to ₹40,000 Cr; ISM 2.0 expands into equipment, materials and Indian IP — reinforcing EMS/components winners.",
            "source": "Budget speech 2026 / PIB",
        },
        {
            "title": "Data centres get explicit fiscal incentive",
            "detail": "Tax holiday until 2047 for eligible foreign cloud firms using Indian DCs; hyperscalers already committing multi-billion USD builds.",
            "source": "Budget 2026 speech; industry DC investment announcements",
        },
        {
            "title": "Power demand compounding from industry + AI",
            "detail": "Manufacturing PLI + data-centre IT load (to ~8–9 GW by 2030e) drive generation, T&D, transformers and storage spend.",
            "source": "Equirus / Financial Express power investment estimates",
        },
    ],
    "workflow": [
        "Macroeconomics",
        "Government Priorities",
        "Future Growth Sectors",
        "Industry Leaders",
        "Fundamental Analysis",
        "Financial Quality",
        "Valuation",
        "Technical Entry",
    ],
    "warning": (
        "Most retail investors reverse this order and buy good companies in weak "
        "sectors. Sector tailwinds usually dominate stock-picking skill over 1–3 years."
    ),
}


SECTORS: list[dict[str, Any]] = [
    # ── Tier 1 ──────────────────────────────────────────────
    {
        "id": "defence",
        "name": "Defence",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Large order books, import substitution, export ambition (~USD 5.3 bn by 2029e).",
        "drivers": [
            "Record MoD capital acquisition budget",
            "Positive indigenisation lists & private participation",
            "Export push via iDEX / policy support",
            "Border infrastructure (BRO) spillover",
        ],
        "policies": ["defence_indi", "make_in_india", "capex"],
        "validation": [
            "Budget 2026-27: MoD ₹7.85 lakh Cr; capital acquisition ~₹1.85 lakh Cr",
            "HAL / BEL multi-year capex & order-book disclosures",
            "KPMG FY2026: defence FDI route raised; export target USD 5.3 bn by 2029",
        ],
        "risks": [
            "Order execution delays",
            "Working-capital intensity",
            "Valuation froth after multi-year re-rating",
        ],
        "universe_sectors": ["Defence"],
        "example_symbols": ["HAL", "BEL", "MAZDOCK", "BDL", "COCHINSHIP", "GRSE", "SOLARINDS"],
    },
    {
        "id": "electronics",
        "name": "Electronics Manufacturing (EMS)",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "China+1 + PLI/ECMS creating multi-year capacity and mix upgrade cycle.",
        "drivers": [
            "Smartphone / wearables / IT hardware localisation",
            "Component scheme scale-up (₹40,000 Cr)",
            "Export-oriented manufacturing clusters",
            "Operating leverage as utilisation rises",
        ],
        "policies": ["pli", "ecms", "ism2", "make_in_india"],
        "validation": [
            "ECMS outlay increased to ₹40,000 Cr after oversubscription",
            "ISM 2.0 announced in Budget 2026",
            "Dixon and peers: sustained revenue CAGR disclosures",
        ],
        "risks": [
            "Customer concentration",
            "Low-margin assembly vs component mix",
            "Policy / incentive timing risk",
        ],
        "universe_sectors": ["Electronics", "Consumer Durables"],
        "example_symbols": ["DIXON", "KAYNES", "SYRMA", "PGEL", "AMBER", "HAVELLS"],
    },
    {
        "id": "data_centers",
        "name": "Data Centers & Digital Infra",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "AI/cloud demand + Budget tax holiday till 2047 for eligible cloud operators.",
        "drivers": [
            "Hyperscaler capex in India",
            "AI inference / cloud localisation",
            "Power, land, cooling ecosystem spend",
            "Tax holiday incentive until 2047",
        ],
        "policies": ["data_centre", "capex", "renewables"],
        "validation": [
            "Budget 2026: tax holiday till 2047 for eligible foreign cloud via Indian DCs",
            "Equirus: DC IT load 1.5 GW → 8–9 GW by 2030e",
            "Large-group FY27 digital infra capex guidance",
        ],
        "risks": [
            "Power / transmission bottlenecks",
            "Long gestation & high capex",
            "Listed pure-plays are limited — often conglomerate exposure",
        ],
        "universe_sectors": ["Power", "Infrastructure", "Telecom", "Conglomerate"],
        "example_symbols": ["POWERGRID", "TATAPOWER", "ADANIENT", "RELIANCE", "BHARTIARTL"],
    },
    {
        "id": "power_equipment",
        "name": "Power Equipment & T&D",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Electricity demand + RE integration + transformer/cable shortages favour equipment makers.",
        "drivers": [
            "Grid modernisation & interstate transmission",
            "Data-centre and manufacturing load growth",
            "Transformer / cable / switchgear order books",
            "PSU T&D capex (e.g. Power Grid FY27 guidance)",
        ],
        "policies": ["capex", "renewables", "data_centre"],
        "validation": [
            "Power Grid FY27 capex guidance ~₹37,000 Cr",
            "Electricity sector share of private capex nearly doubling in MOSPI survey",
            "Industry reports of T&D capacity constraints vs RE additions",
        ],
        "risks": [
            "Commodity input cost swings",
            "Execution / bid aggression",
            "Cyclical order lumpiness",
        ],
        "universe_sectors": ["Capital Goods", "Cables", "Power", "Engineering"],
        "example_symbols": ["CGPOWER", "SIEMENS", "ABB", "BHEL", "POLYCAB", "KEI", "POWERGRID"],
    },
    {
        "id": "renewables",
        "name": "Renewable Energy",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Solar/wind/storage remain core national energy-security and capex themes.",
        "drivers": [
            "Utility-scale solar & wind parks",
            "FDRE / storage tenders",
            "Green hydrogen early ecosystem",
            "Module / EPC / IPP value chain",
        ],
        "policies": ["renewables", "pli", "capex"],
        "validation": [
            "Corporate FY27 investment pipelines skewed to energy/RE",
            "Equirus: ~₹50 tn power-system investment need by FY32",
            "KPMG: national RE / green hydrogen missions ongoing",
        ],
        "risks": [
            "Tariff / offtake risk",
            "Transmission curtailment",
            "High leverage at pure-play IPPs",
        ],
        "universe_sectors": ["Power", "Energy"],
        "example_symbols": ["TATAPOWER", "NTPC", "NHPC", "SJVN", "TORNTPOWER", "SUZLON"],
    },
    {
        "id": "railways",
        "name": "Railways",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Multi-year railway modernisation and financing chain (IRFC, coaches, infra).",
        "drivers": [
            "Rolling stock & Vande Bharat cascade",
            "Electrification and signalling",
            "Dedicated freight / logistics",
            "Financing via IRFC and allied PSUs",
        ],
        "policies": ["rail", "capex", "gati"],
        "validation": [
            "Continued railway budget emphasis within public capex",
            "IRFC / CONCOR / IRCTC as listed proxies for traffic & financing",
            "Private participation in coach manufacturing expanding",
        ],
        "risks": [
            "PSU valuation sensitivity to bond yields",
            "Execution delays on mega projects",
            "Traffic cyclicality for logistics proxies",
        ],
        "universe_sectors": ["NBFC", "Logistics", "Travel", "Capital Goods"],
        "example_symbols": ["IRFC", "IRCTC", "CONCOR", "TITAGARH", "TEXRAIL"],
    },
    {
        "id": "capital_goods",
        "name": "Capital Goods",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Manufacturing boom + private factory modernisation lifts industrial capex cycle.",
        "drivers": [
            "Factory automation & capacity expansion",
            "Power and process-plant equipment",
            "Import substitution in industrial machinery",
            "Rising machinery share of private capex",
        ],
        "policies": ["make_in_india", "pli", "capex"],
        "validation": [
            "MOSPI: machinery & equipment share of private capex rising to ~70%",
            "Siemens / ABB / Cummins India order commentary reflecting industrial demand",
            "Bankers citing greenfield borrowing for factories",
        ],
        "risks": [
            "Global industrial slowdown spillover",
            "Long working-capital cycles",
            "High expectations already in multiples",
        ],
        "universe_sectors": ["Capital Goods", "Engineering", "Industrial Automation"],
        "example_symbols": ["SIEMENS", "ABB", "CUMMINSIND", "CGPOWER", "THERMAX", "HONASA"],
    },
    {
        "id": "industrial_automation",
        "name": "Industrial Automation",
        "tier": 1,
        "growth_probability": 5,
        "horizon": "1–3 years",
        "why": "Factory modernisation, quality/export competitiveness and labour productivity push.",
        "drivers": [
            "PLC / drives / robotics adoption",
            "Electronics & auto plant upgrades",
            "Energy-efficiency retrofits",
            "Make-in-India quality standards",
        ],
        "policies": ["make_in_india", "pli", "ism2"],
        "validation": [
            "Capex mix shifting to machinery upgrades rather than land",
            "Global automation majors' India growth commentary",
            "EMS / auto ancillary capacity additions requiring automation",
        ],
        "risks": [
            "Technology import dependence",
            "Capex pause if utilisation dips",
            "Limited listed pure-plays",
        ],
        "universe_sectors": ["Capital Goods", "Engineering", "Electronics"],
        "example_symbols": ["SIEMENS", "ABB", "HONAUT", "KAYNES"],
    },
    # ── Tier 2 ──────────────────────────────────────────────
    {
        "id": "hospitals",
        "name": "Hospitals",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Structural healthcare demand, bed expansion and ARPOB mix upgrade.",
        "drivers": ["Bed capacity expansion", "Insurance penetration", "Specialty mix"],
        "policies": ["capex"],
        "validation": ["Listed hospital chains guiding mid-teens+ revenue growth", "Private equity / chain consolidation ongoing"],
        "risks": ["Regulatory pricing", "Doctor attrition", "Capex gestation"],
        "universe_sectors": ["Healthcare"],
        "example_symbols": ["APOLLOHOSP", "MAXHEALTH", "FORTIS", "MEDANTA"],
    },
    {
        "id": "diagnostics",
        "name": "Diagnostics",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Preventive health + network expansion; competitive intensity elevated.",
        "drivers": ["B2C network", "B2B hospital contracts", "Wellness packages"],
        "policies": [],
        "validation": ["Organised chains expanding collection centres", "Post-COVID normalisation still leaves volume growth runway"],
        "risks": ["Price competition", "Franchise quality control"],
        "universe_sectors": ["Healthcare"],
        "example_symbols": ["LALPATHLAB", "METROPOLIS", "THYROCARE"],
    },
    {
        "id": "pharma_cdmo",
        "name": "Pharma CDMO",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Global outsourcing + Biopharma SHAKTI / PLI support for complex manufacturing.",
        "drivers": ["CDMO order wins", "Complex API / fermentation", "USFDA compliance premium"],
        "policies": ["pli"],
        "validation": ["Budget 2026 Biopharma SHAKTI ₹10,000 Cr over 5 years", "CDMO peers reporting multi-year order visibility"],
        "risks": ["FDA observations", "Client concentration", "Currency"],
        "universe_sectors": ["Pharma"],
        "example_symbols": ["DIVISLAB", "LAURUSLABS", "SYNGENE", "BIOCON"],
    },
    {
        "id": "specialty_chem",
        "name": "Specialty Chemicals",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Import substitution and China+1; Budget proposes chemical park support.",
        "drivers": ["Agrochem intermediates", "Fluorochemicals", "Performance chemicals"],
        "policies": ["make_in_india", "pli"],
        "validation": ["Budget 2026: scheme for 3 dedicated Chemical Parks", "Export mix upgrade at quality names"],
        "risks": ["Global chem downcycle", "Feedstock volatility"],
        "universe_sectors": ["Chemicals"],
        "example_symbols": ["SRF", "PIIND", "DEEPAKNTR", "NAVINFLUOR", "AARTI"],
    },
    {
        "id": "logistics",
        "name": "Logistics",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Gati Shakti + e-commerce / manufacturing freight growth.",
        "drivers": ["Express logistics", "Container rail", "3PL outsourcing"],
        "policies": ["gati", "capex"],
        "validation": ["Bank credit for warehouses rising", "CONCOR / Delhivery volume commentary"],
        "risks": ["Fuel costs", "Fragmented competition"],
        "universe_sectors": ["Logistics"],
        "example_symbols": ["CONCOR", "DELHIVERY", "TCI", "MAHLOG"],
    },
    {
        "id": "warehousing",
        "name": "Warehousing & Industrial Real Estate",
        "tier": 2,
        "growth_probability": 4,
        "horizon": "1–3 years",
        "why": "Grade-A warehouse demand from retail, 3PL and manufacturing.",
        "drivers": ["E-commerce dark stores / hubs", "Manufacturing park adjacency", "REIT capital"],
        "policies": ["gati", "make_in_india"],
        "validation": ["Corporate borrowing for warehouses cited by bankers", "Industrial leasing absorption in key corridors"],
        "risks": ["Interest-rate sensitivity", "Localised oversupply"],
        "universe_sectors": ["Infrastructure", "Logistics", "Realty"],
        "example_symbols": ["PRESTIGE", "GODREJPROP", "INDIGO"],
    },
    # ── Tier 3 ──────────────────────────────────────────────
    {
        "id": "tourism",
        "name": "Tourism & Hotels",
        "tier": 3,
        "growth_probability": 3,
        "horizon": "1–3 years",
        "why": "Domestic travel recovery and premium hotel ARRs; more cyclical than Tier-1.",
        "drivers": ["Domestic leisure", "MICE", "Premium room inventory"],
        "policies": [],
        "validation": ["Listed hotel chains reporting ARR / occupancy resilience"],
        "risks": ["Discretionary spend cuts", "Geopolitical shocks"],
        "universe_sectors": ["Hospitality", "Travel"],
        "example_symbols": ["INDHOTEL", "LEMONTREE", "IRCTC"],
    },
    {
        "id": "aviation",
        "name": "Aviation",
        "tier": 3,
        "growth_probability": 3,
        "horizon": "1–3 years",
        "why": "Traffic growth intact but fuel, FX and competitive intensity keep risk high.",
        "drivers": ["Domestic traffic", "Fleet expansion", "Airport infra"],
        "policies": ["capex"],
        "validation": ["IndiGo scale advantages; airport concession capex"],
        "risks": ["ATF volatility", "Yield wars", "High operating leverage"],
        "universe_sectors": ["Aviation"],
        "example_symbols": ["INDIGO", "GI", "GPPL"],
    },
    {
        "id": "ev_components",
        "name": "EV Components",
        "tier": 3,
        "growth_probability": 3,
        "horizon": "1–3 years",
        "why": "Structural EV shift but adoption pace and policy support vary by segment.",
        "drivers": ["2W / 4W electrification", "Battery localisation", "Auto ancillary mix shift"],
        "policies": ["pli", "make_in_india"],
        "validation": ["OEM EV launches accelerating; ancillary localisation plans"],
        "risks": ["Technology obsolescence", "Subsidy changes", "Margin compression"],
        "universe_sectors": ["Auto Ancillary", "Auto"],
        "example_symbols": ["SONACOMS", "MOTHERSON", "BOSCHLTD", "UNOMINDA"],
    },
    {
        "id": "water",
        "name": "Water Infrastructure",
        "tier": 3,
        "growth_probability": 3,
        "horizon": "1–3 years",
        "why": "Jal Jeevan / urban water reuse — long runway, lumpy orders.",
        "drivers": ["Municipal contracts", "Industrial water treatment", "Desal / reuse"],
        "policies": ["capex"],
        "validation": ["State / central water mission outlays recurring in budgets"],
        "risks": ["Receivables from government", "Project delays"],
        "universe_sectors": ["Engineering", "Infrastructure"],
        "example_symbols": ["VA TECH", "IONEXCHANG", "LT"],
    },
    {
        "id": "nuclear",
        "name": "Nuclear Supply Chain",
        "tier": 3,
        "growth_probability": 3,
        "horizon": "1–3 years",
        "why": "Budget customs relief for nuclear project goods; early but strategic.",
        "drivers": ["NPCIL project pipeline", "Small modular reactor discourse", "Component localisation"],
        "policies": ["capex", "renewables"],
        "validation": ["Budget 2026 customs duty exemptions for nuclear project goods"],
        "risks": ["Long gestation", "Limited listed pure-plays", "Regulatory complexity"],
        "universe_sectors": ["Capital Goods", "Engineering", "Power"],
        "example_symbols": ["LTTS", "BHEL", "LT"],
    },
]


SCORECARD_WEIGHTS: dict[str, int] = {
    "sector_outlook": 15,
    "government_support": 10,
    "revenue_growth": 10,
    "profit_growth": 10,
    "roe_roce": 10,
    "cash_flow": 10,
    "debt": 10,
    "management_quality": 10,
    "valuation": 10,
    "technical_strength": 5,
}


FUNDAMENTAL_THRESHOLDS: dict[str, Any] = {
    "sales_growth": {"minimum": 15, "ideal": 20, "excellent": 25},
    "profit_growth": {"minimum": 20, "ideal": 25, "excellent": 30},
    "eps_growth": {"minimum": 15, "ideal": 20, "excellent": 25},
    "roe": {"minimum": 15, "ideal": 18, "excellent": 22},
    "roce": {"minimum": 18, "ideal": 20, "excellent": 25},
    "debt_equity": {"ideal": 0.30, "good": 0.50, "avoid": 1.0},
    "interest_coverage": {"minimum": 5, "ideal": 10},
    "promoter_holding": {"preferred": 50},
    "pledged_shares": {"max_ok": 2, "ideal": 0},
    "peg": {"ideal": 1.5, "good": 2.0},
}


CHECKLISTS: dict[str, Any] = {
    "buy_hold": {
        "title": "Buy & Hold (1–2 years core)",
        "horizon": "1–2 years (extendable)",
        "items": [
            "Industry has government / structural support",
            "Business easy to understand with clear moat",
            "Sales growth ≥ 15% (ideal ≥ 20%) stably over 3–5 years",
            "Profit growth ≥ 20%; EPS growth ≥ 15%",
            "ROE ≥ 15% and ROCE ≥ 18%",
            "Operating & net margins stable or rising",
            "Operating cash flow positive (multi-year); FCF constructive",
            "Debt/Equity ideally < 0.5 (sector-aware for banks)",
            "Interest coverage ≥ 5× (ideal ≥ 10×)",
            "Promoter holding healthy; pledge ≈ 0",
            "No serial equity dilution",
            "Valuation reasonable vs growth (PEG discipline)",
        ],
    },
    "multibagger": {
        "title": "Multibagger Contender (1–2 years asymmetric)",
        "horizon": "1–2 years (asymmetric multi-year)",
        "items": [
            "Small/mid-cap with large addressable market",
            "Revenue growth > 20–25%",
            "Profit growth > 25%",
            "ROCE > 20%",
            "Low debt / manageable leverage",
            "Capacity expansion coming online",
            "Strong order book or recurring demand",
            "Industry growing faster than GDP",
            "Benefiting from structural government policies",
            "PEG not excessive vs growth runway",
            "Operating leverage visible as utilisation rises",
            "Accept higher miss-rate — size positions accordingly",
        ],
    },
    "swing": {
        "title": "Swing Trade (< 1 year)",
        "horizon": "Weeks to < 12 months",
        "items": [
            "Quarterly sales growth > 15%",
            "Quarterly profit growth > 20%",
            "Earnings upgrades / positive estimate revisions",
            "Increasing institutional ownership preferred",
            "Healthy balance sheet (no distress)",
            "Price above 50 DMA and 200 DMA",
            "Relative strength outperforming Nifty",
            "Volume expansion on breakouts",
            "Strong sector momentum",
            "Breakout from multi-month consolidation preferred",
            "Use stops — swing score ≠ long-term warrant",
        ],
    },
    "red_flags": {
        "title": "Red Flags — Avoid / Exit",
        "horizon": "Any",
        "items": [
            "Auditor resignation",
            "Promoter pledge rising",
            "Persistent negative operating cash flow",
            "High / rising debt without coverage",
            "Falling operating margins",
            "Frequent equity dilution",
            "Opaque related-party transactions",
            "Corporate governance controversies",
            "Large contingent liabilities",
            "Inventory build-up without sales growth",
        ],
    },
    "government": {
        "title": "Government Support Checklist",
        "horizon": "Before any long-horizon buy",
        "items": [
            "PLI Scheme beneficiary industry?",
            "Make in India / China+1 relevance?",
            "Defence indigenisation?",
            "Semiconductor / electronics mission?",
            "PM Gati Shakti / logistics?",
            "Railway modernisation?",
            "Solar / storage / green hydrogen?",
            "Digital India / AI / Data Centre policy?",
            "If YES on multiple — long-term probability improves",
        ],
    },
}


PIPELINE_STAGES: list[dict[str, Any]] = [
    {
        "stage": 1,
        "name": "Initial Screener",
        "from_count": "5,000+ listed",
        "to_count": "~100 candidates",
        "focus": "Sector tier, liquidity, basic growth & leverage gates",
        "actions": [
            "Keep Tier-1 / Tier-2 sector exposure preferred",
            "Drop illiquid micro-caps for core sleeves",
            "Require minimum growth or quality anchors",
            "Exclude clear red-flag balance sheets",
        ],
    },
    {
        "stage": 2,
        "name": "Deep Fundamental Stress Test",
        "from_count": "~100",
        "to_count": "~20",
        "focus": "Full 100-point scorecard + cash flow + management quality",
        "actions": [
            "Score sector + government support",
            "Stress ROE/ROCE, margins, CFO vs PAT",
            "Check dilution, pledge, contingent liabilities",
            "Read annual report guidance & capital allocation",
        ],
    },
    {
        "stage": 3,
        "name": "Valuation + Technical Timing",
        "from_count": "~20",
        "to_count": "~5 high conviction",
        "focus": "PEG / relative multiples + entry timing",
        "actions": [
            "Compare PE/EV-EBITDA vs peers & history",
            "Prefer PEG < 1.5–2 for growth names",
            "Confirm trend (50/200 DMA) for tactical entries",
            "Size by conviction and downside — not score alone",
        ],
    },
]


# Symbol-level overrides for listed proxies that sit in broad sectors (e.g. IRFC in NBFC)
SYMBOL_SECTOR_OVERRIDE: dict[str, str] = {
    "IRFC": "railways",
    "IRCTC": "railways",
    "CONCOR": "logistics",
    "RVNL": "railways",
    "IRCON": "railways",
    "TITAGARH": "railways",
    "TEXRAIL": "railways",
    "POWERGRID": "power_equipment",
    "CGPOWER": "power_equipment",
    "POLYCAB": "power_equipment",
    "KEI": "power_equipment",
    "SIEMENS": "industrial_automation",
    "ABB": "industrial_automation",
    "HONAUT": "industrial_automation",
    "DIXON": "electronics",
    "KAYNES": "electronics",
    "SYRMA": "electronics",
    "PGEL": "electronics",
    "AMBER": "electronics",
    "HAL": "defence",
    "BEL": "defence",
    "MAZDOCK": "defence",
    "BDL": "defence",
    "COCHINSHIP": "defence",
    "GRSE": "defence",
    "SOLARINDS": "defence",
    "DATAPATTNS": "defence",
    "TATAPOWER": "renewables",
    "SUZLON": "renewables",
    "INOXWIND": "renewables",
    "NTPC": "renewables",
    "NHPC": "renewables",
    "SJVN": "renewables",
    "APOLLOHOSP": "hospitals",
    "MAXHEALTH": "hospitals",
    "FORTIS": "hospitals",
    "MEDANTA": "hospitals",
    "LALPATHLAB": "diagnostics",
    "METROPOLIS": "diagnostics",
    "DIVISLAB": "pharma_cdmo",
    "LAURUSLABS": "pharma_cdmo",
    "SYNGENE": "pharma_cdmo",
    "BIOCON": "pharma_cdmo",
    "DELHIVERY": "logistics",
    "INDIGO": "aviation",
    "INDHOTEL": "tourism",
    "LEMONTREE": "tourism",
}


def get_sector(sector_id: str) -> dict[str, Any] | None:
    for sector in SECTORS:
        if sector["id"] == sector_id:
            return sector
    return None


def sectors_by_tier(tier: int | None = None) -> list[dict[str, Any]]:
    if tier is None:
        return SECTORS
    return [s for s in SECTORS if s["tier"] == tier]


def research_sector_for_symbol(symbol: str, stock_sector: str) -> dict[str, Any]:
    override = SYMBOL_SECTOR_OVERRIDE.get(symbol.upper())
    if override:
        found = get_sector(override)
        if found:
            return found
    return sector_outlook_for_stock_sector(stock_sector)


# Exact universe-sector → research-sector overrides (avoid false Tier-1 links)
SECTOR_ALIAS: dict[str, str] = {
    "defence": "defence",
    "electronics": "electronics",
    "capital goods": "capital_goods",
    "engineering": "capital_goods",
    "cables": "power_equipment",
    "power": "renewables",
    "energy": "renewables",
    "chemicals": "specialty_chem",
    "pharma": "pharma_cdmo",
    "healthcare": "hospitals",
    "logistics": "logistics",
    "hospitality": "tourism",
    "travel": "tourism",
    "aviation": "aviation",
    "auto ancillary": "ev_components",
    "auto": "ev_components",
    "realty": "warehousing",
    "infrastructure": "railways",
    # Keep financing NBFCs neutral — only explicit rail financiers map via symbol lists
    "nbfc": "other",
    "banking": "other",
    "financials": "other",
    "fintech": "other",
    "it": "other",
    "fmcg": "other",
    "consumer": "other",
    "retail": "other",
    "telecom": "data_centers",
    "conglomerate": "data_centers",
    "metals": "other",
    "cement": "other",
    "pipes": "other",
    "plastics": "other",
    "steel products": "other",
    "apparel": "other",
    "internet": "other",
    "consumer durables": "electronics",
}


def sector_outlook_for_stock_sector(stock_sector: str) -> dict[str, Any]:
    """Map a universe stock sector string to the best matching research sector."""
    stock_sector_l = stock_sector.lower().strip()
    alias = SECTOR_ALIAS.get(stock_sector_l)
    if alias == "other":
        return {
            "id": "other",
            "name": stock_sector,
            "tier": 3,
            "growth_probability": 2,
            "policies": [],
        }
    if alias:
        found = get_sector(alias)
        if found:
            return found

    # Fallback: exact universe_sectors membership, prefer better tier
    best = None
    for sector in SECTORS:
        for us in sector["universe_sectors"]:
            if us.lower() == stock_sector_l:
                if best is None or sector["tier"] < best["tier"]:
                    best = sector
                break
    if best is None:
        return {
            "id": "other",
            "name": stock_sector,
            "tier": 3,
            "growth_probability": 2,
            "policies": [],
        }
    return best
