"""Shared formatting, MediScope AI SVG logo & animated AI widgets, single-side border CSS, and UI helpers."""

from __future__ import annotations

import base64
from html import escape

import streamlit as st

from src.config import PALETTE, PROJECT_ROOT

LOGO_SIDEBAR_PATH = PROJECT_ROOT / "assets" / "mediscope_logo.svg"
LOGO_ICON_PATH = PROJECT_ROOT / "assets" / "mediscope_icon.svg"

# Crisp 24x24 clinical vector SVG paths (Lucide-inspired hospital & AI icons)
_ICON_PATHS: dict[str, str] = {
    "hospital": (
        '<path d="M12 6v4"/><path d="M14 8h-4"/>'
        '<path d="M14 18v-4a2 2 0 0 0-4 0v4"/>'
        '<path d="M18 10h2a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2v-8a2 2 0 0 1 2-2h2"/>'
        '<path d="M18 22V4a2 2 0 0 0-2-2H8a2 2 0 0 0-2 2v18"/>'
    ),
    "heart_pulse": (
        '<path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3'
        'c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5'
        'c0 2.3 1.5 4.05 3 5.5l7 7Z"/>'
        '<path d="M3.22 12H9.5l1.5-3 2 4.5 1.5-3h5.27"/>'
    ),
    "stethoscope": (
        '<path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/>'
        '<path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/>'
        '<circle cx="20" cy="10" r="2"/>'
    ),
    "bed": (
        '<path d="M2 4v16"/><path d="M2 8h18a2 2 0 0 1 2 2v10"/>'
        '<path d="M2 17h20"/><path d="M6 8v9"/>'
        '<circle cx="6" cy="12" r="1.5"/>'
    ),
    "ambulance": (
        '<path d="M10 10H6"/><path d="M8 8v4"/>'
        '<path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/>'
        '<path d="M19 18h2a1 1 0 0 0 1-1v-3.28a1 1 0 0 0-.684-.948l-1.923-.641a1 1 0 0 1-.578-.502l-1.539-3.076A1 1 0 0 0 16.382 8H14"/>'
        '<circle cx="7" cy="18" r="2"/><circle cx="17" cy="18" r="2"/>'
    ),
    "clipboard": (
        '<rect width="8" height="4" x="8" y="2" rx="1" ry="1"/>'
        '<path d="M16 4h2a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h2"/>'
        '<path d="M9 12h6"/><path d="M12 9v6"/>'
    ),
    "dollar_shield": (
        '<circle cx="12" cy="12" r="9"/>'
        '<path d="M14.8 9A2 2 0 0 0 13 8h-2a2 2 0 0 0 0 4h2a2 2 0 0 1 0 4h-2a2 2 0 0 1-1.8-1"/>'
        '<path d="M12 6v2m0 8v2"/>'
    ),
    "receipt": (
        '<path d="M4 2v20l2-1 2 1 2-1 2 1 2-1 2 1 2-1 2 1V2l-2 1-2-1-2 1-2-1-2 1-2-1-2 1Z"/>'
        '<path d="M8 7h8"/><path d="M8 11h8"/><path d="M8 15h5"/>'
    ),
    "clock": (
        '<circle cx="12" cy="12" r="10"/>'
        '<polyline points="12 6 12 12 16 14"/>'
    ),
    "activity": (
        '<path d="M22 12h-2.48a2 2 0 0 0-1.93 1.46l-2.35 8.36a.25.25 0 0 1-.48 0L9.24 2.18a.25.25 0 0 0-.48 0l-2.35 8.36A2 2 0 0 1 4.49 12H2"/>'
    ),
    "building": (
        '<rect width="16" height="20" x="4" y="2" rx="2" ry="2"/>'
        '<path d="M9 22v-4h6v4"/>'
        '<path d="M8 6h.01"/><path d="M16 6h.01"/><path d="M12 6h.01"/>'
        '<path d="M12 10h.01"/><path d="M12 14h.01"/>'
        '<path d="M16 10h.01"/><path d="M16 14h.01"/>'
        '<path d="M8 10h.01"/><path d="M8 14h.01"/>'
    ),
    "brain_ai": (
        '<path d="M12 5a3 3 0 1 0-5.997.125 4 4 0 0 0-2.526 5.77 4 4 0 0 0 .556 6.588A4 4 0 1 0 12 18Z"/>'
        '<path d="M12 5a3 3 0 1 1 5.997.125 4 4 0 0 1 2.526 5.77 4 4 0 0 1-.556 6.588A4 4 0 1 1 12 18Z"/>'
        '<path d="M15 13a4.5 4.5 0 0 1-3-4 4.5 4.5 0 0 1-3 4"/>'
    ),
    "shield_check": (
        '<path d="M20 13c0 5-3.5 7.5-7.66 8.95a1 1 0 0 1-.67-.01C7.5 20.5 4 18 4 13V6a1 1 0 0 1 1-1c2 0 4.5-1.2 6.24-2.72a1.17 1.17 0 0 1 1.52 0C14.51 3.81 17 5 19 5a1 1 0 0 1 1 1z"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "filter": (
        '<polygon points="22 3 2 3 10 12.46 10 19 14 21 14 12.46 22 3"/>'
    ),
    "users": (
        '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>'
        '<circle cx="9" cy="7" r="4"/>'
        '<path d="M22 21v-2a4 4 0 0 0-3-3.87"/>'
        '<path d="M16 3.13a4 4 0 0 1 0 7.75"/>'
    ),
    "chart": (
        '<path d="M3 3v16a2 2 0 0 0 2 2h16"/>'
        '<path d="M18 17V9"/><path d="M13 17V5"/><path d="M8 17v-3"/>'
    ),
    "medical_kit": (
        '<path d="M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/>'
        '<rect width="20" height="14" x="2" y="6" rx="2"/>'
        '<path d="M12 10v6"/><path d="M9 13h6"/>'
    ),
    "gauge": (
        '<path d="m12 14 4-4"/>'
        '<path d="M3.34 19a10 10 0 1 1 17.32 0"/>'
    ),
    "database": (
        '<ellipse cx="12" cy="5" rx="9" ry="3"/>'
        '<path d="M3 5v14a9 3 0 0 0 18 0V5"/>'
        '<path d="M3 12a9 3 0 0 0 18 0"/>'
    ),
    "alert": (
        '<path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3"/>'
        '<path d="M12 9v4"/><path d="M12 17h.01"/>'
    ),
    "check_circle": (
        '<circle cx="12" cy="12" r="10"/>'
        '<path d="m9 12 2 2 4-4"/>'
    ),
    "cross": (
        '<path d="M11 2a2 2 0 0 0-2 2v5H4a2 2 0 0 0-2 2v2c0 1.1.9 2 2 2h5v5c0 1.1.9 2 2 2h2a2 2 0 0 0 2-2v-5h5a2 2 0 0 0 2-2v-2a2 2 0 0 0-2-2h-5V4a2 2 0 0 0-2-2h-2z"/>'
    ),
}

# Soft visible medical-plus (+) & clinical telemetry grid background tile
_CLINICAL_BG_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="76" height="76" viewBox="0 0 76 76" fill="none">'
    '<path d="M76 0H0V76" stroke="#1A7887" stroke-opacity="0.10" stroke-width="0.9"/>'
    '<path d="M38 14V26M32 20H44" stroke="#0D9488" stroke-opacity="0.22" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M12 52V60M8 56H16" stroke="#10234B" stroke-opacity="0.13" stroke-width="1.8" stroke-linecap="round"/>'
    '<circle cx="62" cy="56" r="1.5" fill="#0D9488" fill-opacity="0.22"/>'
    "</svg>"
)
_CLINICAL_BG_URI = "data:image/svg+xml;base64," + base64.b64encode(_CLINICAL_BG_SVG.encode("utf-8")).decode("ascii")


def get_hospital_icon(
    name: str,
    color: str = "#0D9488",
    size: int = 18,
    stroke_width: float = 2.0,
    extra_style: str = "",
) -> str:
    """Return an inline crisp clinical SVG icon HTML string."""
    paths = _ICON_PATHS.get(name, _ICON_PATHS["heart_pulse"])
    style_attr = f' style="{extra_style}"' if extra_style else ""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" '
        f'viewBox="0 0 24 24" fill="none" stroke="{color}" stroke-width="{stroke_width}" '
        f'stroke-linecap="round" stroke-linejoin="round"{style_attr}>{paths}</svg>'
    )


def get_mediscope_logo_svg(size: int = 42) -> str:
    """Return the signature MediScope AI Hospital Plus + ECG Neural Logo SVG."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 48 48" fill="none">'
        '<defs>'
        '<linearGradient id="ms_logo_grad" x1="0" y1="0" x2="48" y2="48" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#0D9488"/>'
        '<stop offset="55%" stop-color="#0F766E"/>'
        '<stop offset="100%" stop-color="#10234B"/>'
        '</linearGradient>'
        '</defs>'
        '<rect x="2" y="2" width="44" height="44" rx="13" fill="url(#ms_logo_grad)"/>'
        '<path d="M21 11C21 9.9 21.9 9 23 9H25C26.1 9 27 9.9 27 11V21H37C38.1 21 39 21.9 39 23V25C39 26.1 38.1 27 37 27H27V37C27 38.1 26.1 39 25 39H23C21.9 39 21 38.1 21 37V27H11C9.9 27 9 26.1 9 25V23C9 21.9 9.9 21 11 21H21V11Z" fill="#FFFFFF" fill-opacity="0.22"/>'
        '<path d="M8 25.5H15L19 16L24 33L29 19L33 25.5H40" stroke="#FFFFFF" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="40" cy="25.5" r="2.3" fill="#5EEAD4"/>'
        '<circle cx="8" cy="25.5" r="2.0" fill="#99F6E4"/>'
        '</svg>'
    )
    return svg


def get_doctor_nurse_svg(width: int = 156, height: int = 104) -> str:
    """Return a crisp vector illustration of a Doctor and Nurse clinical care team."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 180 120" fill="none" class="ai-bob">'
        '<rect x="6" y="8" width="168" height="104" rx="18" fill="#EAF6F5" stroke="#BFE7E2" stroke-width="1.5"/>'
        # Subtle medical plus badge at top center
        '<circle cx="90" cy="24" r="10" fill="#0D9488"/>'
        '<path d="M90 19V29M85 24H95" stroke="#FFFFFF" stroke-width="2.4" stroke-linecap="round"/>'
        # Doctor (Left)
        '<g transform="translate(24, 24)">'
        '<path d="M12 84C12 66 20 58 34 58C48 58 56 66 56 84Z" fill="#FFFFFF" stroke="#10234B" stroke-width="1.6"/>'
        '<path d="M26 58L34 72L42 58" fill="#E6F5F4"/>'
        '<path d="M29 58L34 69L39 58" stroke="#0D9488" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        # Stethoscope around doctor neck
        '<path d="M22 60C22 72 28 76 34 76C40 76 46 72 46 60" stroke="#10234B" stroke-width="2" stroke-linecap="round"/>'
        '<circle cx="46" cy="70" r="3" fill="#0D9488" stroke="#10234B" stroke-width="1.2"/>'
        # Doctor head & hair
        '<circle cx="34" cy="39" r="14" fill="#F3C6A5" stroke="#10234B" stroke-width="1.5"/>'
        '<path d="M20 37C20 27 26 22 34 22C42 22 48 27 48 37C44 31 38 30 34 30C29 30 24 32 20 37Z" fill="#1E293B"/>'
        '<circle cx="29" cy="40" r="1.6" fill="#0F172A"/>'
        '<circle cx="39" cy="40" r="1.6" fill="#0F172A"/>'
        '<path d="M30 46Q34 49 38 46" stroke="#9A3412" stroke-width="1.6" stroke-linecap="round"/>'
        '<text x="34" y="96" text-anchor="middle" font-family="sans-serif" font-size="8.5" font-weight="800" fill="#10234B">DOCTOR</text>'
        '</g>'
        # Nurse (Right)
        '<g transform="translate(88, 24)">'
        '<path d="M12 84C12 66 20 58 34 58C48 58 56 66 56 84Z" fill="#0D9488" stroke="#0F766E" stroke-width="1.6"/>'
        '<path d="M27 58L34 66L41 58" fill="#CCFBF1"/>'
        # Clipboard in nurse hand
        '<rect x="44" y="66" width="13" height="16" rx="2.5" fill="#FFFFFF" stroke="#10234B" stroke-width="1.3"/>'
        '<path d="M47 71H54M47 75H52" stroke="#0D9488" stroke-width="1.4" stroke-linecap="round"/>'
        # Nurse head, hair & nurse cap with cross
        '<circle cx="34" cy="39" r="14" fill="#F5CBA7" stroke="#10234B" stroke-width="1.5"/>'
        '<path d="M20 39C20 28 26 23 34 23C42 23 48 28 48 39C45 33 40 31 34 31C28 31 23 33 20 39Z" fill="#334155"/>'
        '<path d="M24 23L27 14H41L44 23Z" fill="#FFFFFF" stroke="#0D9488" stroke-width="1.4"/>'
        '<path d="M34 16V21M31.5 18.5H36.5" stroke="#E11D48" stroke-width="1.7" stroke-linecap="round"/>'
        '<circle cx="29" cy="40" r="1.6" fill="#0F172A"/>'
        '<circle cx="39" cy="40" r="1.6" fill="#0F172A"/>'
        '<path d="M30 46Q34 49 38 46" stroke="#9A3412" stroke-width="1.6" stroke-linecap="round"/>'
        '<text x="34" y="96" text-anchor="middle" font-family="sans-serif" font-size="8.5" font-weight="800" fill="#0F766E">NURSE</text>'
        '</g>'
        '</svg>'
    )


def get_ai_assistant_svg(size: int = 96) -> str:
    """Return an animated clinical AI hospital assistant emblem for the Studio Grid."""
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 110 110" fill="none" class="ai-bob">'
        '<defs>'
        '<linearGradient id="ai_body" x1="20" y1="15" x2="90" y2="95" gradientUnits="userSpaceOnUse">'
        '<stop offset="0%" stop-color="#0D9488"/>'
        '<stop offset="100%" stop-color="#10234B"/>'
        '</linearGradient>'
        '</defs>'
        '<circle cx="55" cy="55" r="48" fill="#E6F5F4" stroke="#99F6E4" stroke-width="2"/>'
        '<rect x="26" y="30" width="58" height="46" rx="16" fill="url(#ai_body)"/>'
        '<rect x="33" y="39" width="44" height="24" rx="10" fill="#081734"/>'
        '<circle cx="45" cy="51" r="4.2" fill="#5EEAD4"/>'
        '<circle cx="65" cy="51" r="4.2" fill="#5EEAD4"/>'
        '<path d="M48 57Q55 61 62 57" stroke="#99F6E4" stroke-width="2.2" stroke-linecap="round"/>'
        '<path d="M55 17V30" stroke="#0D9488" stroke-width="3" stroke-linecap="round"/>'
        '<circle cx="55" cy="15" r="5" fill="#14B8A6" stroke="#FFFFFF" stroke-width="2"/>'
        '<path d="M52 84H58M55 81V87" stroke="#0D9488" stroke-width="2.6" stroke-linecap="round"/>'
        '<rect x="19" y="45" width="7" height="16" rx="3.5" fill="#14B8A6"/>'
        '<rect x="84" y="45" width="7" height="16" rx="3.5" fill="#14B8A6"/>'
        '</svg>'
    )
    return svg


def get_bed_monitor_svg(avg_los: float, median_los: float) -> str:
    """Return a clean SVG clinical stay & ECG monitor widget for the Studio Grid."""
    fill_pct = min(100, max(12, int((avg_los / 12.0) * 100)))
    med_x = min(176, max(24, int(18 + (median_los / 12.0) * 164)))
    avg_x = min(176, max(24, int(18 + (avg_los / 12.0) * 164)))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 120" width="100%" height="118" fill="none">'
        '<rect x="4" y="4" width="192" height="112" rx="14" fill="#0A1E3D" stroke="#0D9488" stroke-width="1.6"/>'
        '<path d="M16 42H48L58 22L68 62L78 28L86 42H122L130 30L138 52L145 42H184" '
        'stroke="#2DD4BF" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'
        '<circle cx="184" cy="42" r="3" fill="#5EEAD4"/>'
        '<text x="16" y="20" font-family="sans-serif" font-size="9" font-weight="700" fill="#99F6E4">INPATIENT BED TELEMETRY</text>'
        '<text x="184" y="20" text-anchor="end" font-family="sans-serif" font-size="9" font-weight="700" fill="#34D399">LIVE</text>'
        '<rect x="18" y="80" width="164" height="10" rx="5" fill="#1E3A6E"/>'
        f'<rect x="18" y="80" width="{int(1.64 * fill_pct)}" height="10" rx="5" fill="#14B8A6"/>'
        f'<line x1="{med_x}" y1="75" x2="{med_x}" y2="95" stroke="#FFFFFF" stroke-width="2"/>'
        f'<line x1="{avg_x}" y1="75" x2="{avg_x}" y2="95" stroke="#FBBF24" stroke-width="2"/>'
        f'<text x="18" y="106" font-family="sans-serif" font-size="8.5" font-weight="700" fill="#E2E8F0">Median: {median_los:.1f}d</text>'
        f'<text x="182" y="106" text-anchor="end" font-family="sans-serif" font-size="8.5" font-weight="700" fill="#FDE68A">Mean: {avg_los:.2f}d</text>'
        '</svg>'
    )


def _inline_icon_data_uri() -> str:
    """Return base64 data URI for the MediScope AI icon SVG."""
    if LOGO_ICON_PATH.exists():
        raw = LOGO_ICON_PATH.read_bytes()
        b64 = base64.b64encode(raw).decode("ascii")
        return f"data:image/svg+xml;base64,{b64}"
    return ""


def format_currency(value: float) -> str:
    """Format a dollar value compactly or cleanly."""
    if value >= 1_000_000_000:
        return f"${value / 1_000_000_000:,.2f}B"
    if value >= 1_000_000:
        return f"${value / 1_000_000:,.2f}M"
    return f"${value:,.0f}"


def format_number(value: float | int) -> str:
    """Format an integer count with thousands separators."""
    return f"{int(round(value)):,}"


def inject_custom_css() -> None:
    """Inject MediScope AI CSS: visible clinical bg + cards with ONLY single-side colored left border."""
    st.markdown(
        f"""
        <style>
        /* Visible tinted clinical teal-blue backdrop with medical-plus (+) pattern */
        .stApp {{
            background-color: #D4E6F0;
            background-image:
                url("{_CLINICAL_BG_URI}"),
                radial-gradient(circle at 10% 8%, rgba(13, 148, 136, 0.20) 0%, transparent 40%),
                radial-gradient(circle at 90% 14%, rgba(16, 35, 75, 0.14) 0%, transparent 42%),
                linear-gradient(145deg, #D0E3EE 0%, #DFEFF4 52%, #CEE7E3 100%);
            background-attachment: fixed;
            color: {PALETTE["text_primary"]};
        }}
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding-top: 2.75rem !important;
            padding-bottom: 1.5rem;
            max-width: 1380px;
        }}
        header[data-testid="stHeader"] {{
            background: rgba(212, 230, 240, 0.80);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(13, 148, 136, 0.18);
        }}

        /* Hospital Command Sidebar */
        section[data-testid="stSidebar"] {{
            background:
                radial-gradient(circle at 20% 10%, rgba(20, 184, 166, 0.2), transparent 45%),
                linear-gradient(180deg, #07152F 0%, {PALETTE["navy"]} 52%, #091E42 100%);
            color: {PALETTE["white"]};
            border-right: 1px solid rgba(94, 234, 212, 0.26);
            box-shadow: 4px 0 24px rgba(7, 21, 47, 0.2);
        }}
        section[data-testid="stSidebar"] * {{
            color: {PALETTE["white"]};
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {{
            border-radius: 10px;
            margin: 1px 8px;
            padding: 0.38rem 0.72rem;
            border: 1px solid transparent;
            transition: all 0.16s ease;
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {{
            background-color: rgba(13, 148, 136, 0.24);
            border-color: rgba(94, 234, 212, 0.32);
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background: linear-gradient(90deg, rgba(13, 148, 136, 0.45), rgba(13, 148, 136, 0.16));
            border-left: 3px solid #5EEAD4;
            font-weight: 700;
        }}
        section[data-testid="stSidebar"] .stSelectbox label,
        section[data-testid="stSidebar"] .stMultiSelect label,
        section[data-testid="stSidebar"] .stSlider label {{
            color: #99F6E4 !important;
            font-weight: 600;
            font-size: 0.79rem;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background-color: rgba(255, 255, 255, 0.96) !important;
            border: 1px solid rgba(94, 234, 212, 0.55) !important;
            color: {PALETTE["navy"]} !important;
            border-radius: 10px !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] input {{
            color: {PALETTE["navy"]} !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] input::placeholder {{
            color: #475569 !important;
            opacity: 1 !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] span,
        section[data-testid="stSidebar"] div[data-baseweb="select"] div {{
            color: {PALETTE["navy"]} !important;
        }}
        section[data-testid="stSidebar"] [data-baseweb="tag"],
        section[data-testid="stSidebar"] [data-baseweb="tag"] span {{
            background-color: {PALETTE["teal"]} !important;
            color: #FFFFFF !important;
            border-radius: 6px !important;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] svg {{
            fill: #334155 !important;
            color: #334155 !important;
        }}
        section[data-testid="stSidebar"] [data-baseweb="tag"] svg {{
            fill: #FFFFFF !important;
            color: #FFFFFF !important;
        }}
        section[data-testid="stSidebar"] .stButton > button,
        section[data-testid="stSidebar"] .stDownloadButton > button {{
            background: linear-gradient(135deg, #14B8A6, {PALETTE["teal_dark"]});
            color: {PALETTE["white"]};
            border: 1px solid rgba(153, 246, 228, 0.45);
            border-radius: 99px;
            font-weight: 700;
        }}
        .sidebar-status-card {{
            background: rgba(13, 148, 136, 0.22);
            border: 1px solid rgba(94, 234, 212, 0.38);
            border-radius: 14px;
            padding: 0.65rem 0.85rem;
            margin-bottom: 0.7rem;
        }}
        .sidebar-status-title {{
            display: flex;
            align-items: center;
            gap: 0.42rem;
            font-size: 0.71rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #5EEAD4 !important;
            margin-bottom: 0.14rem;
        }}
        .sidebar-status-val {{
            font-size: 0.83rem;
            font-weight: 600;
            color: #F8FAFC !important;
        }}
        .sidebar-section-lbl {{
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.85rem;
            font-weight: 700;
            color: #FFFFFF !important;
            margin: 0.25rem 0 0.45rem 0;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.28);
        }}

        /* Animations */
        @keyframes clinicalPulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.75); }}
            70% {{ box-shadow: 0 0 0 6px rgba(52, 211, 153, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }}
        }}
        @keyframes aiBob {{
            0%, 100% {{ transform: translateY(0px); }}
            50% {{ transform: translateY(-4px); }}
        }}
        .ai-bob {{
            animation: aiBob 3.4s ease-in-out infinite;
        }}
        .live-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #10B981;
            display: inline-block;
            animation: clinicalPulse 2.1s infinite;
            flex-shrink: 0;
        }}

        /* Clean AI Brand Header (Compact) */
        .mediscope-header {{
            position: relative;
            overflow: hidden;
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(12px);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.68rem 1.1rem;
            margin-bottom: 0.68rem;
            box-shadow: 0 6px 18px rgba(15, 41, 51, 0.07);
        }}
        .mediscope-dept-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.36rem;
            background: #E6F5F4;
            color: {PALETTE["teal_dark"]};
            border-radius: 999px;
            padding: 0.12rem 0.6rem;
            font-size: 0.67rem;
            font-weight: 800;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }}
        h1.mediscope-title,
        .stMarkdown h1.mediscope-title,
        [data-testid="stMarkdownContainer"] h1.mediscope-title {{
            color: {PALETTE["navy"]} !important;
            font-size: 1.32rem !important;
            font-weight: 800 !important;
            margin: 0.16rem 0 0 0 !important;
            padding: 0 !important;
            line-height: 1.18 !important;
            letter-spacing: -0.015em;
        }}
        p.mediscope-subtitle,
        .stMarkdown p.mediscope-subtitle {{
            color: #475569 !important;
            font-size: 0.84rem !important;
            margin: 0.16rem 0 0 0 !important;
        }}
        .mode-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.38rem;
            background: #EFF6FF;
            color: {PALETTE["navy"]};
            border: 1px solid #BFDBFE;
            border-radius: 999px;
            padding: 0.25rem 0.78rem;
            font-size: 0.74rem;
            font-weight: 700;
            white-space: nowrap;
        }}

        /* 3-Panel Clinical AI Studio Grid (Compact) */
        .studio-grid {{
            display: grid;
            grid-template-columns: 1fr 1.45fr 1fr;
            gap: 12px;
            align-items: stretch;
            margin: 0.1rem 0 0.68rem 0;
        }}
        .studio-panel {{
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(12px);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.78rem 0.92rem;
            box-shadow: 0 6px 18px rgba(15, 41, 51, 0.07);
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            transition: transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
        }}
        .studio-panel.ai-navy {{
            border-color: #C7D7E8;
        }}
        .studio-panel:hover {{
            transform: translateY(-3px);
            border-color: rgba(13, 148, 136, 0.55);
            box-shadow: 0 14px 30px rgba(13, 148, 136, 0.14);
        }}
        .eyebrow {{
            font-size: 0.70rem;
            font-weight: 800;
            letter-spacing: 0.08em;
            text-transform: uppercase;
            color: {PALETTE["teal_dark"]} !important;
        }}
        .soft-bar {{
            width: 100%;
            height: 7px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
            margin-top: 0.35rem;
        }}
        .soft-fill {{
            height: 100%;
            background: linear-gradient(90deg, {PALETTE["teal"]}, #2DD4BF);
            border-radius: 999px;
        }}

        /* Compact Telemetry Quick-Bar */
        .telemetry-ribbon {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.45rem;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #D5E4EC;
            border-radius: 16px;
            padding: 0.48rem 0.85rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 6px 16px rgba(15, 41, 51, 0.06);
        }}
        .telemetry-chip {{
            display: inline-flex;
            align-items: center;
            gap: 0.36rem;
            font-size: 0.76rem;
            color: {PALETTE["navy"]};
            font-weight: 600;
            padding: 0.16rem 0.56rem;
            border-radius: 999px;
            background: #F1F7FA;
        }}
        .telemetry-chip strong {{
            color: {PALETTE["teal_dark"]};
            font-weight: 800;
        }}

        /* Proper AI KPI Cards: Uniform Clean Border & Elevated Glass Pop */
        .kpi-card {{
            background: rgba(255, 255, 255, 0.96);
            backdrop-filter: blur(10px);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.82rem 0.95rem;
            box-shadow: 0 7px 20px rgba(15, 41, 51, 0.07);
            transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
            height: 100%;
        }}
        .kpi-card:hover {{
            transform: translateY(-3px);
            border-color: rgba(13, 148, 136, 0.55);
            box-shadow: 0 12px 26px rgba(13, 148, 136, 0.15);
        }}
        .kpi-card.navy-accent {{
            border-color: #CBD9E8;
        }}
        .kpi-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.5rem;
            margin-bottom: 0.22rem;
        }}
        .kpi-label {{
            color: #475569;
            font-size: 0.69rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            line-height: 1.25;
        }}
        .kpi-icon-badge {{
            width: 30px;
            height: 30px;
            border-radius: 9px;
            background: #E6F5F4;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .kpi-card.navy-accent .kpi-icon-badge {{
            background: #EEF2FF;
        }}
        .kpi-value {{
            color: {PALETTE["navy"]};
            font-size: 1.32rem;
            font-weight: 800;
            line-height: 1.15;
            font-variant-numeric: tabular-nums;
        }}
        .kpi-delta {{
            display: inline-flex;
            align-items: center;
            gap: 0.28rem;
            color: {PALETTE["teal_dark"]};
            font-size: 0.72rem;
            font-weight: 600;
            margin-top: 0.32rem;
            background: #E6F5F4;
            padding: 0.13rem 0.5rem;
            border-radius: 999px;
        }}
        .kpi-card.navy-accent .kpi-delta {{
            color: {PALETTE["navy"]};
            background: #EFF6FF;
        }}

        /* Editorial Centered Divider Section Headers (inspired by reference repo) */
        .sec-wrap {{
            margin: 1rem 0 0.6rem 0;
        }}
        .sec-divider {{
            display: flex;
            align-items: center;
            gap: 10px;
            color: {PALETTE["teal"]};
            opacity: 0.75;
        }}
        .sec-line {{
            flex: 1;
            height: 1px;
            background: linear-gradient(90deg, transparent, #94A3B8, transparent);
        }}
        .sec-ornament {{
            display: inline-flex;
            align-items: center;
            justify-content: center;
            padding: 2px 6px;
            background: rgba(255, 255, 255, 0.85);
            border-radius: 999px;
        }}
        .sec-head-row {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-top: 0.32rem;
        }}
        .sec-title {{
            color: {PALETTE["navy"]} !important;
            font-size: 1.05rem !important;
            font-weight: 800 !important;
            margin: 0 !important;
            padding: 0 !important;
        }}
        .sec-sub {{
            color: #475569;
            font-size: 0.78rem;
            margin: 0.1rem 0 0 0;
        }}
        .sec-tag {{
            background: {PALETTE["navy"]};
            color: #FFFFFF;
            border-radius: 999px;
            padding: 0.15rem 0.6rem;
            font-size: 0.66rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
        }}

        /* Compact Quick-Pulse Strip */
        .pulse-tile {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #D5E4EC;
            border-radius: 16px;
            padding: 0.62rem 0.88rem;
            box-shadow: 0 6px 16px rgba(15, 41, 51, 0.07);
            transition: transform 0.15s ease, border-color 0.15s ease;
        }}
        .pulse-tile:hover {{
            transform: translateY(-2px);
            border-color: rgba(13, 148, 136, 0.5);
        }}
        .pulse-tile-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.28rem;
        }}
        .pulse-tile-lbl {{
            display: flex;
            align-items: center;
            gap: 0.38rem;
            font-size: 0.75rem;
            font-weight: 700;
            color: {PALETTE["navy"]};
        }}
        .pulse-tile-val {{
            font-size: 0.82rem;
            font-weight: 800;
            color: {PALETTE["teal_dark"]};
            font-variant-numeric: tabular-nums;
        }}
        .pulse-bar-bg {{
            width: 100%;
            height: 6px;
            background: #E2E8F0;
            border-radius: 999px;
            overflow: hidden;
        }}
        .pulse-bar-fill {{
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, {PALETTE["teal"]}, #2DD4BF);
        }}
        .pulse-tile-note {{
            font-size: 0.70rem;
            color: #64748B;
            margin-top: 0.22rem;
        }}

        /* Quick-Launch Ward Tiles: Clean Uniform AI Card */
        .quick-ward {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.72rem 0.86rem 0.62rem 0.86rem;
            box-shadow: 0 7px 18px rgba(15, 41, 51, 0.07);
            margin-bottom: 0.25rem;
            transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
        }}
        .quick-ward:hover {{
            transform: translateY(-3px);
            border-color: rgba(13, 148, 136, 0.55);
            box-shadow: 0 12px 24px rgba(13, 148, 136, 0.15);
        }}
        .quick-ward.navy {{
            border-color: #CBD9E8;
        }}
        .quick-ward-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.4rem;
            margin-bottom: 0.24rem;
        }}
        .quick-ward-icon {{
            width: 30px;
            height: 30px;
            border-radius: 9px;
            background: #E6F5F4;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .quick-ward.navy .quick-ward-icon {{
            background: #EEF2FF;
        }}
        .quick-ward-pill {{
            font-size: 0.64rem;
            font-weight: 700;
            color: {PALETTE["teal_dark"]};
            background: #E6F5F4;
            border-radius: 999px;
            padding: 0.12rem 0.5rem;
            white-space: nowrap;
        }}
        .quick-ward.navy .quick-ward-pill {{
            color: {PALETTE["navy"]};
            background: #EEF2FF;
        }}
        .quick-ward-title {{
            font-size: 0.88rem;
            font-weight: 800;
            color: {PALETTE["navy"]};
            margin: 0.04rem 0 0.12rem 0;
            line-height: 1.2;
        }}
        .quick-ward-sub {{
            font-size: 0.73rem;
            color: #475569;
            margin: 0;
            line-height: 1.3;
        }}

        /* Guide & Insight Callouts (Uniform Clean AI Border) */
        .guide-box {{
            display: flex;
            align-items: center;
            gap: 0.72rem;
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #D5E4EC;
            border-radius: 16px;
            padding: 0.68rem 0.98rem;
            color: {PALETTE["text_primary"]};
            font-size: 0.84rem;
            margin: 0.55rem 0 0.75rem 0;
            line-height: 1.44;
            box-shadow: 0 6px 16px rgba(15, 41, 51, 0.06);
        }}
        .guide-icon-wrap {{
            width: 32px;
            height: 32px;
            border-radius: 9px;
            background: #EEF2FF;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .insight-box {{
            display: flex;
            align-items: center;
            gap: 0.72rem;
            background: #EFFAF8;
            border: 1px solid #BFE7E2;
            border-radius: 16px;
            padding: 0.7rem 0.98rem;
            color: {PALETTE["navy"]};
            font-size: 0.84rem;
            margin: 0.6rem 0 0.8rem 0;
            line-height: 1.44;
            box-shadow: 0 6px 16px rgba(13, 148, 136, 0.07);
        }}
        .insight-icon-wrap {{
            width: 32px;
            height: 32px;
            border-radius: 9px;
            background: #FFFFFF;
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .filter-banner {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            background: #FFFBEB;
            border: 1px solid #FCD34D;
            border-radius: 14px;
            padding: 0.52rem 0.9rem;
            color: #78350F;
            font-size: 0.83rem;
            font-weight: 600;
            margin-bottom: 0.72rem;
        }}

        /* Triage & Bed Capacity Meter (Page 8) */
        .triage-card {{
            background: rgba(255, 255, 255, 0.96);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.95rem 1.15rem;
            margin: 0.55rem 0 0.85rem 0;
            box-shadow: 0 8px 22px rgba(15, 41, 51, 0.08);
        }}
        .triage-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            border-radius: 999px;
            padding: 0.22rem 0.74rem;
            font-size: 0.76rem;
            font-weight: 700;
        }}

        /* Pill Buttons, Chart Cards, Forms & DataFrames */
        [data-testid="stBaseButton-primary"], button[kind="primary"] {{
            border-radius: 99px !important;
            font-weight: 700 !important;
        }}
        [data-testid="stBaseButton-secondary"], button[kind="secondary"],
        [data-testid="stDownloadButton"] button, [data-testid="stFormSubmitButton"] button {{
            border-radius: 99px !important;
            font-weight: 600 !important;
        }}
        div[data-testid="stPlotlyChart"] {{
            background: rgba(255, 255, 255, 0.97);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 0.45rem 0.55rem 0.18rem 0.55rem;
            box-shadow: 0 8px 24px rgba(15, 41, 51, 0.07);
        }}
        div[data-testid="stDataFrame"] {{
            background: rgba(255, 255, 255, 0.97);
            border: 1px solid #D5E4EC;
            border-radius: 16px;
            padding: 0.35rem;
            box-shadow: 0 7px 18px rgba(15, 41, 51, 0.06);
        }}
        div[data-testid="stForm"] {{
            background: rgba(255, 255, 255, 0.97);
            border: 1px solid #D5E4EC;
            border-radius: 18px;
            padding: 1rem 1.15rem;
            box-shadow: 0 8px 22px rgba(15, 41, 51, 0.07);
        }}
        div[data-testid="stPageLink"] a {{
            border-radius: 14px;
            border: 1px solid #CFE0E8;
            background: rgba(255, 255, 255, 0.97);
            padding: 0.56rem 0.85rem;
            font-size: 0.83rem;
            font-weight: 700;
            color: {PALETTE["navy"]};
            box-shadow: 0 5px 14px rgba(15, 41, 51, 0.06);
            transition: all 0.16s ease;
        }}
        div[data-testid="stPageLink"] a:hover {{
            border-color: {PALETTE["teal"]};
            background: #E6F5F4;
            color: {PALETTE["teal_dark"]};
            transform: translateY(-2px);
            box-shadow: 0 10px 20px rgba(13, 148, 136, 0.14);
        }}
        @media (max-width: 960px) {{
            .studio-grid {{ grid-template-columns: 1fr; }}
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_page_header(
    title: str,
    subtitle: str,
    mode_label: str | None = None,
    icon_name: str = "heart_pulse",
    dept_tag: str = "MEDISCOPE AI CLINICAL ANALYTICS",
) -> None:
    """Render a clean single-side left-bordered header with the MediScope AI Logo on every page."""
    logo_svg = get_mediscope_logo_svg(size=44)
    dept_icon = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=12, stroke_width=2.2)
    badge_svg = get_hospital_icon("brain_ai", color=PALETTE["navy"], size=13, stroke_width=2.1)
    badge_html = (
        f'<span class="mode-badge">{badge_svg}<span>{escape(mode_label)}</span></span>'
        if mode_label
        else ""
    )
    html = (
        '<div class="mediscope-header">'
        '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.65rem;">'
        '<div style="display:flex; align-items:center; gap:0.85rem;">'
        f'<div style="flex-shrink:0;">{logo_svg}</div>'
        '<div>'
        f'<div class="mediscope-dept-pill"><span class="live-dot"></span>{dept_icon}<span>{escape(dept_tag)}</span></div>'
        f'<h1 class="mediscope-title">{escape(title)}</h1>'
        f'<p class="mediscope-subtitle">{escape(subtitle)}</p>'
        "</div></div>"
        f"{badge_html}"
        "</div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_telemetry_ribbon(items: list[tuple[str, str, str]]) -> None:
    """Render a compact clinical telemetry status bar of (icon_name, label, value) chips."""
    chips: list[str] = []
    for icon_name, label, value in items:
        ic = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=13, stroke_width=2.1)
        chips.append(
            f'<span class="telemetry-chip">{ic}<span>{escape(label)}:</span><strong>{escape(value)}</strong></span>'
        )
    st.markdown(f'<div class="telemetry-ribbon">{"".join(chips)}</div>', unsafe_allow_html=True)


def render_kpi_card(
    label: str,
    value: str,
    subtext: str = "",
    navy: bool = False,
    icon_name: str = "heart_pulse",
    sub_icon: str = "activity",
) -> None:
    """Render a high-pop KPI card with colored border ONLY on the left side."""
    accent_cls = "navy-accent" if navy else ""
    icon_color = PALETTE["navy"] if navy else PALETTE["teal_dark"]
    icon_svg = get_hospital_icon(icon_name, color=icon_color, size=16, stroke_width=2.1)
    sub_svg = get_hospital_icon(sub_icon, color=icon_color, size=11, stroke_width=2.2)
    delta_html = (
        f'<div class="kpi-delta">{sub_svg}<span>{escape(subtext)}</span></div>'
        if subtext
        else ""
    )
    html = (
        f'<div class="kpi-card {accent_cls}">'
        '<div class="kpi-top">'
        f'<div class="kpi-label">{escape(label)}</div>'
        f'<div class="kpi-icon-badge">{icon_svg}</div>'
        "</div>"
        f'<div class="kpi-value">{escape(value)}</div>'
        f"{delta_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_section_header(
    title: str,
    subtitle: str = "",
    icon_name: str = "chart",
    tag: str | None = None,
) -> None:
    """Render an editorial centered ornament divider section header."""
    ornament_svg = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=15, stroke_width=2.1)
    sub_html = f'<p class="sec-sub">{escape(subtitle)}</p>' if subtitle else ""
    tag_html = f'<span class="sec-tag">{escape(tag)}</span>' if tag else ""
    kicker_html = f'<div class="eyebrow">{escape(tag)}</div>' if tag else '<div class="eyebrow">CLINICAL MODULE</div>'
    html = (
        '<div class="sec-wrap">'
        '<div class="sec-divider">'
        '<span class="sec-line"></span>'
        f'<span class="sec-ornament">{ornament_svg}</span>'
        '<span class="sec-line"></span>'
        "</div>"
        f"{kicker_html}"
        '<div class="sec-head-row">'
        f'<div><h3 class="sec-title">{escape(title)}</h3>{sub_html}</div>'
        f"{tag_html}"
        "</div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_plain_english_guide(
    heading: str,
    body: str,
    icon_name: str = "stethoscope",
) -> None:
    """Render a compact clinical plain-English explanation card with single-side border."""
    icon_svg = get_hospital_icon(icon_name, color=PALETTE["navy"], size=16, stroke_width=2.0)
    html = (
        '<div class="guide-box">'
        f'<div class="guide-icon-wrap">{icon_svg}</div>'
        f'<div><strong>{escape(heading)}:</strong> {body}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_insight_box(
    heading: str,
    body: str,
    icon_name: str = "shield_check",
) -> None:
    """Render a teal clinical governance or operational insight callout with single-side border."""
    icon_svg = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=16, stroke_width=2.0)
    html = (
        '<div class="insight-box">'
        f'<div class="insight-icon-wrap">{icon_svg}</div>'
        f'<div><strong>{escape(heading)}:</strong> {body}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_pulse_tile(
    label: str,
    value_text: str,
    pct: float,
    note: str,
    icon_name: str = "activity",
    bar_color: str | None = None,
) -> None:
    """Render a compact hospital telemetry progress tile with single-side left border."""
    clamped = max(0.0, min(100.0, float(pct)))
    icon_svg = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=14, stroke_width=2.1)
    fill_style = (
        f"width:{clamped:.1f}%; background:{bar_color};"
        if bar_color
        else f"width:{clamped:.1f}%;"
    )
    html = (
        '<div class="pulse-tile">'
        '<div class="pulse-tile-top">'
        f'<span class="pulse-tile-lbl">{icon_svg}<span>{escape(label)}</span></span>'
        f'<span class="pulse-tile-val">{escape(value_text)}</span>'
        "</div>"
        f'<div class="pulse-bar-bg"><div class="pulse-bar-fill" style="{fill_style}"></div></div>'
        f'<div class="pulse-tile-note">{escape(note)}</div>'
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_active_filter_banner(summary_text: str | None) -> None:
    """Display an explicit banner with an inline SVG filter icon when global filters are active."""
    if summary_text:
        filter_svg = get_hospital_icon("filter", color="#92400E", size=15, stroke_width=2.2)
        st.markdown(
            f'<div class="filter-banner">{filter_svg}<div><strong>Active Cohort Filters:</strong> {escape(summary_text)}</div></div>',
            unsafe_allow_html=True,
        )
