"""Theme blurbs for policy context only — not a fixed stock picks list.

Screen output is computed live from the NSE universe + filings/quotes.
"""

from __future__ import annotations

from .models import ThemeId, ThemeMeta

THEMES: list[ThemeMeta] = [
    ThemeMeta(
        id=ThemeId.DEFENCE,
        title="Defence Electronics & Platforms",
        headline="Structural government support for domestic defence manufacturing",
        policy_backdrop=(
            "Defence capital outlays, indigenisation lists and Make in India continue to "
            "support domestic electronics, shipyards and systems suppliers."
        ),
        structural_drivers=[
            "Defence capital budget growth",
            "Import substitution in electronics & sensors",
            "Export of systems / simulators",
        ],
    ),
    ThemeMeta(
        id=ThemeId.POWER,
        title="Power & Energy Infrastructure",
        headline="Transmission, renewables integration and electrification spend",
        policy_backdrop=(
            "Grid expansion, renewable evacuation, data-centre power density and schemes "
            "such as PM-KUSUM support cables, equipment and solar-pump ecosystems."
        ),
        structural_drivers=[
            "National T&D upgrade",
            "Data centres / industrial electrification",
            "Solar agri pump schemes",
        ],
    ),
    ThemeMeta(
        id=ThemeId.EMS,
        title="Electronics Manufacturing (PLI)",
        headline="PLI and China+1 manufacturing diversification",
        policy_backdrop=(
            "Production-linked incentives and localisation pull EMS/ODM capacity into India "
            "across consumer, industrial and automotive electronics."
        ),
        structural_drivers=["Electronics PLI", "OEM localisation", "ODM value-chain climb"],
    ),
    ThemeMeta(
        id=ThemeId.SPECIALTY_CHEM,
        title="Specialty Chemicals & Battery Materials",
        headline="Import substitution and battery ecosystem build-out",
        policy_backdrop=(
            "Specialty chemistry, battery materials and export niches remain multi-year "
            "themes where process IP and customer qualifications matter."
        ),
        structural_drivers=["EV / ESS materials", "Import substitution", "Export demand"],
    ),
    ThemeMeta(
        id=ThemeId.DIGITAL_GOV,
        title="Digital / Platform Services",
        headline="Digitisation of citizen and financial workflows",
        policy_backdrop="Digital public infrastructure and outsourced citizen/finance workflows.",
        structural_drivers=["Digital India", "Fintech rails", "Citizen services"],
    ),
    ThemeMeta(
        id=ThemeId.EXPORT_MFG,
        title="Export Manufacturing (China+1)",
        headline="Global buyers diversifying supply chains",
        policy_backdrop="China+1 sourcing and FTA optionality for capable exporters.",
        structural_drivers=["China+1", "Export competitiveness"],
    ),
    ThemeMeta(
        id=ThemeId.AUTO_ANCILLARY,
        title="Auto Ancillaries (Selective)",
        headline="Premiumisation and content-per-vehicle shifts",
        policy_backdrop="Selective auto-component winners with OEM depth and promoter alignment.",
        structural_drivers=["Premiumisation", "EV/hybrid content"],
    ),
]
