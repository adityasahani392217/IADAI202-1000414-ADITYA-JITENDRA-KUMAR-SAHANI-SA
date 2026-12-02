"""Shared formatting, hospital SVG icon system, compact pop-card CSS, and UI helpers."""

from __future__ import annotations

import base64
from html import escape

import streamlit as st

from src.config import PALETTE, PROJECT_ROOT

LOGO_SIDEBAR_PATH = PROJECT_ROOT / "assets" / "mediscope_logo.svg"
LOGO_ICON_PATH = PROJECT_ROOT / "assets" / "mediscope_icon.svg"

# Crisp 24x24 clinical vector SVG paths (Lucide-inspired hospital & telemetry icons)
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

# Clearly visible hospital medical-plus (+) & clinical telemetry grid background tile
_CLINICAL_BG_SVG = (
    '<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 72 72" fill="none">'
    '<path d="M72 0H0V72" stroke="#0F766E" stroke-opacity="0.12" stroke-width="0.9"/>'
    '<path d="M36 14V26M30 20H42" stroke="#0D9488" stroke-opacity="0.24" stroke-width="2.2" stroke-linecap="round"/>'
    '<path d="M12 52V60M8 56H16" stroke="#10234B" stroke-opacity="0.14" stroke-width="1.8" stroke-linecap="round"/>'
    '<circle cx="58" cy="54" r="1.6" fill="#0D9488" fill-opacity="0.22"/>'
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


def get_medical_plus_svg(size: int = 24, bg_fill: str = "#14B8A6", plus_fill: str = "#FFFFFF") -> str:
    """Return a bold crisp medical-plus (+) emblem SVG for headers."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 32 32" fill="none">'
        f'<rect x="2" y="2" width="28" height="28" rx="8" fill="{bg_fill}"/>'
        f'<path d="M14 7.5C14 6.95 14.45 6.5 15 6.5H17C17.55 6.5 18 6.95 18 7.5V14H24.5C25.05 14 25.5 14.45 25.5 15V17C25.5 17.55 25.05 18 24.5 18H18V24.5C18 25.05 17.55 25.5 17 25.5H15C14.45 25.5 14 25.05 14 24.5V18H7.5C6.95 18 6.5 17.55 6.5 17V15C6.5 14.45 6.95 14 7.5 14H14V7.5Z" fill="{plus_fill}"/>'
        "</svg>"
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
    """Inject the rich clinical medical-plus background, compact pop-card CSS, and sidebar theme."""
    st.markdown(
        f"""
        <style>
        /* Distinct hospital teal-blue tinted backdrop with visible medical-plus (+) pattern */
        .stApp {{
            background-color: #CFE2EE;
            background-image:
                url("{_CLINICAL_BG_URI}"),
                radial-gradient(circle at 10% 8%, rgba(13, 148, 136, 0.22) 0%, transparent 40%),
                radial-gradient(circle at 92% 14%, rgba(16, 35, 75, 0.16) 0%, transparent 42%),
                radial-gradient(circle at 75% 88%, rgba(20, 184, 166, 0.18) 0%, transparent 44%),
                linear-gradient(145deg, #CCE0ED 0%, #D9EAF1 50%, #CBE5E2 100%);
            background-attachment: fixed;
            color: {PALETTE["text_primary"]};
        }}
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding-top: 3.1rem !important;
            padding-bottom: 2rem;
            max-width: 1420px;
        }}
        header[data-testid="stHeader"] {{
            background: rgba(204, 224, 237, 0.78);
            backdrop-filter: blur(10px);
            border-bottom: 1px solid rgba(13, 148, 136, 0.22);
        }}

        /* Hospital Command Sidebar */
        section[data-testid="stSidebar"] {{
            background:
                radial-gradient(circle at 20% 10%, rgba(20, 184, 166, 0.2), transparent 45%),
                linear-gradient(180deg, #07152F 0%, {PALETTE["navy"]} 50%, #091E42 100%);
            color: {PALETTE["white"]};
            border-right: 1px solid rgba(94, 234, 212, 0.26);
            box-shadow: 4px 0 24px rgba(7, 21, 47, 0.2);
        }}
        section[data-testid="stSidebar"] * {{
            color: {PALETTE["white"]};
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {{
            border-radius: 9px;
            margin: 1px 8px;
            padding: 0.38rem 0.7rem;
            border: 1px solid transparent;
            transition: all 0.16s ease;
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {{
            background-color: rgba(13, 148, 136, 0.24);
            border-color: rgba(94, 234, 212, 0.32);
            transform: translateX(2px);
        }}
        section[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {{
            background: linear-gradient(90deg, rgba(13, 148, 136, 0.45), rgba(13, 148, 136, 0.16));
            border-color: rgba(94, 234, 212, 0.58);
            box-shadow: 0 4px 12px rgba(13, 148, 136, 0.24);
            font-weight: 700;
        }}
        section[data-testid="stSidebar"] .stSelectbox label,
        section[data-testid="stSidebar"] .stMultiSelect label,
        section[data-testid="stSidebar"] .stSlider label {{
            color: #99F6E4 !important;
            font-weight: 600;
            font-size: 0.79rem;
            letter-spacing: 0.02em;
        }}
        section[data-testid="stSidebar"] div[data-baseweb="select"] > div {{
            background-color: rgba(255, 255, 255, 0.96) !important;
            border: 1px solid rgba(94, 234, 212, 0.55) !important;
            color: {PALETTE["navy"]} !important;
            border-radius: 9px !important;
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
            border-radius: 9px;
            font-weight: 700;
            transition: all 0.16s ease;
        }}
        section[data-testid="stSidebar"] .stButton > button:hover,
        section[data-testid="stSidebar"] .stDownloadButton > button:hover {{
            background: linear-gradient(135deg, #2DD4BF, {PALETTE["teal"]});
            transform: translateY(-1px);
            box-shadow: 0 5px 14px rgba(13, 148, 136, 0.35);
        }}
        .sidebar-status-card {{
            background: linear-gradient(135deg, rgba(13, 148, 136, 0.25), rgba(15, 118, 110, 0.14));
            border: 1px solid rgba(94, 234, 212, 0.4);
            border-radius: 11px;
            padding: 0.62rem 0.8rem;
            margin-bottom: 0.7rem;
        }}
        .sidebar-status-title {{
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.72rem;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #5EEAD4 !important;
            margin-bottom: 0.16rem;
        }}
        .sidebar-status-val {{
            font-size: 0.84rem;
            font-weight: 600;
            color: #F8FAFC !important;
        }}
        .sidebar-section-lbl {{
            display: flex;
            align-items: center;
            gap: 0.45rem;
            font-size: 0.86rem;
            font-weight: 700;
            color: #FFFFFF !important;
            margin: 0.25rem 0 0.45rem 0;
            padding-bottom: 0.35rem;
            border-bottom: 1px solid rgba(148, 163, 184, 0.28);
        }}

        /* Live pulse indicator */
        @keyframes clinicalPulse {{
            0% {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0.75); }}
            70% {{ box-shadow: 0 0 0 6px rgba(52, 211, 153, 0); }}
            100% {{ box-shadow: 0 0 0 0 rgba(52, 211, 153, 0); }}
        }}
        .live-dot {{
            width: 7px;
            height: 7px;
            border-radius: 50%;
            background: #34D399;
            display: inline-block;
            animation: clinicalPulse 2.1s infinite;
            flex-shrink: 0;
        }}

        /* Compact Sleek Medical-Plus (+) Header Banner */
        .mediscope-header {{
            position: relative;
            overflow: hidden;
            background:
                radial-gradient(circle at 86% 25%, rgba(45, 212, 191, 0.28), transparent 44%),
                linear-gradient(120deg, #081734 0%, #102A54 55%, #0D7672 100%);
            border: 1px solid rgba(94, 234, 212, 0.4);
            border-radius: 14px;
            padding: 0.78rem 1.2rem;
            margin-bottom: 0.75rem;
            box-shadow: 0 10px 26px rgba(8, 23, 52, 0.20), inset 0 1px 0 rgba(255, 255, 255, 0.12);
        }}
        .mediscope-plus-badge {{
            width: 42px;
            height: 42px;
            border-radius: 11px;
            background: rgba(255, 255, 255, 0.14);
            border: 1px solid rgba(153, 246, 228, 0.5);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.22);
        }}
        .mediscope-dept-pill {{
            display: inline-flex;
            align-items: center;
            gap: 0.36rem;
            background: rgba(13, 148, 136, 0.32);
            color: #99F6E4;
            border: 1px solid rgba(94, 234, 212, 0.45);
            border-radius: 999px;
            padding: 0.10rem 0.55rem;
            font-size: 0.66rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            text-transform: uppercase;
        }}
        h1.mediscope-title,
        .stMarkdown h1.mediscope-title,
        [data-testid="stMarkdownContainer"] h1.mediscope-title {{
            color: #FFFFFF !important;
            font-size: 1.28rem !important;
            font-weight: 800 !important;
            margin: 0.14rem 0 0 0 !important;
            padding: 0 !important;
            line-height: 1.18 !important;
            letter-spacing: -0.01em;
            text-shadow: 0 1px 4px rgba(0, 0, 0, 0.28);
        }}
        p.mediscope-subtitle,
        .stMarkdown p.mediscope-subtitle {{
            color: #CBD5E1 !important;
            font-size: 0.82rem !important;
            margin: 0.16rem 0 0 0 !important;
        }}
        .mode-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.38rem;
            background: rgba(255, 255, 255, 0.14);
            color: #ECFEFF;
            border: 1px solid rgba(153, 246, 228, 0.45);
            border-radius: 999px;
            padding: 0.24rem 0.72rem;
            font-size: 0.73rem;
            font-weight: 700;
            white-space: nowrap;
        }}

        /* Compact Telemetry Quick-Bar */
        .telemetry-ribbon {{
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 0.45rem;
            background: rgba(255, 255, 255, 0.94);
            border: 1px solid rgba(148, 163, 184, 0.38);
            border-radius: 11px;
            padding: 0.44rem 0.75rem;
            margin-bottom: 0.72rem;
            box-shadow: 0 5px 14px rgba(10, 28, 64, 0.08);
        }}
        .telemetry-chip {{
            display: inline-flex;
            align-items: center;
            gap: 0.38rem;
            font-size: 0.76rem;
            color: {PALETTE["navy"]};
            font-weight: 600;
            padding: 0.16rem 0.54rem;
            border-radius: 999px;
            background: #F1F5F9;
            border: 1px solid #CBD5E1;
        }}
        .telemetry-chip strong {{
            color: {PALETTE["teal_dark"]};
            font-weight: 800;
        }}

        /* Compact High-Pop KPI Cards */
        .kpi-card {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.42);
            border-top: 3.5px solid {PALETTE["teal"]};
            border-radius: 13px;
            padding: 0.72rem 0.88rem;
            box-shadow: 0 8px 20px rgba(10, 28, 64, 0.10);
            transition: transform 0.16s ease, box-shadow 0.16s ease, border-color 0.16s ease;
            height: 100%;
        }}
        .kpi-card:hover {{
            transform: translateY(-3px);
            box-shadow: 0 14px 28px rgba(13, 148, 136, 0.20);
            border-color: {PALETTE["teal"]};
        }}
        .kpi-card.navy-accent {{
            border-top-color: {PALETTE["navy"]};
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
            border-radius: 8px;
            background: linear-gradient(135deg, #E6F5F4, #CCFBF1);
            border: 1px solid rgba(13, 148, 136, 0.30);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .kpi-card.navy-accent .kpi-icon-badge {{
            background: linear-gradient(135deg, #EEF2FF, #DBEAFE);
            border-color: rgba(16, 35, 75, 0.22);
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
            margin-top: 0.3rem;
            background: #ECFEFF;
            border: 1px solid rgba(13, 148, 136, 0.20);
            padding: 0.12rem 0.48rem;
            border-radius: 999px;
        }}
        .kpi-card.navy-accent .kpi-delta {{
            color: {PALETTE["navy"]};
            background: #EFF6FF;
            border-color: rgba(37, 99, 235, 0.20);
        }}

        /* Section headers */
        .section-hdr {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.7rem;
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.40);
            border-left: 4px solid {PALETTE["teal"]};
            border-radius: 11px;
            margin: 0.85rem 0 0.55rem 0;
            padding: 0.45rem 0.8rem;
            box-shadow: 0 5px 14px rgba(10, 28, 64, 0.07);
        }}
        .section-hdr-left {{
            display: flex;
            align-items: center;
            gap: 0.55rem;
        }}
        .section-hdr-icon {{
            width: 28px;
            height: 28px;
            border-radius: 8px;
            background: linear-gradient(135deg, #E6F5F4, #CCFBF1);
            border: 1px solid rgba(13, 148, 136, 0.28);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .section-hdr-title {{
            color: {PALETTE["navy"]};
            font-size: 0.96rem;
            font-weight: 800;
            margin: 0;
        }}
        .section-hdr-sub {{
            color: #475569;
            font-size: 0.75rem;
            margin: 0;
        }}
        .section-hdr-tag {{
            background: {PALETTE["navy"]};
            color: #FFFFFF;
            border-radius: 999px;
            padding: 0.15rem 0.56rem;
            font-size: 0.65rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            text-transform: uppercase;
            white-space: nowrap;
        }}

        /* Compact Quick-Pulse Strip */
        .pulse-tile {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.42);
            border-radius: 11px;
            padding: 0.55rem 0.8rem;
            box-shadow: 0 6px 15px rgba(10, 28, 64, 0.08);
            transition: transform 0.15s ease;
        }}
        .pulse-tile:hover {{
            transform: translateY(-2px);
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

        /* Compact Quick-Launch Ward Tiles (4-col snappy grid) */
        .quick-ward {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.45);
            border-top: 3.5px solid {PALETTE["teal"]};
            border-radius: 12px;
            padding: 0.65rem 0.78rem 0.55rem 0.78rem;
            box-shadow: 0 7px 18px rgba(10, 28, 64, 0.09);
            margin-bottom: 0.24rem;
            transition: transform 0.16s ease, box-shadow 0.16s ease;
        }}
        .quick-ward:hover {{
            transform: translateY(-3px);
            box-shadow: 0 12px 24px rgba(13, 148, 136, 0.18);
        }}
        .quick-ward.navy {{
            border-top-color: {PALETTE["navy"]};
        }}
        .quick-ward-top {{
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 0.4rem;
            margin-bottom: 0.26rem;
        }}
        .quick-ward-icon {{
            width: 30px;
            height: 30px;
            border-radius: 8px;
            background: linear-gradient(135deg, #E6F5F4, #CCFBF1);
            border: 1px solid rgba(13, 148, 136, 0.25);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .quick-ward.navy .quick-ward-icon {{
            background: linear-gradient(135deg, #EEF2FF, #DBEAFE);
            border-color: rgba(16, 35, 75, 0.2);
        }}
        .quick-ward-pill {{
            font-size: 0.65rem;
            font-weight: 700;
            color: #FFFFFF;
            background: {PALETTE["teal_dark"]};
            border-radius: 999px;
            padding: 0.1rem 0.46rem;
            white-space: nowrap;
        }}
        .quick-ward.navy .quick-ward-pill {{
            background: {PALETTE["navy"]};
        }}
        .quick-ward-title {{
            font-size: 0.87rem;
            font-weight: 800;
            color: {PALETTE["navy"]};
            margin: 0.05rem 0 0.12rem 0;
            line-height: 1.2;
        }}
        .quick-ward-sub {{
            font-size: 0.72rem;
            color: #475569;
            margin: 0;
            line-height: 1.3;
        }}

        /* Compact Guide & Insight Callouts */
        .guide-box {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.42);
            border-left: 4px solid {PALETTE["navy"]};
            border-radius: 11px;
            padding: 0.62rem 0.9rem;
            color: {PALETTE["text_primary"]};
            font-size: 0.84rem;
            margin: 0.55rem 0 0.75rem 0;
            line-height: 1.42;
            box-shadow: 0 5px 14px rgba(10, 28, 64, 0.07);
        }}
        .guide-icon-wrap {{
            width: 30px;
            height: 30px;
            border-radius: 8px;
            background: #EEF2FF;
            border: 1px solid rgba(16, 35, 75, 0.16);
            display: flex;
            align-items: center;
            justify-content: center;
            flex-shrink: 0;
        }}
        .insight-box {{
            display: flex;
            align-items: center;
            gap: 0.7rem;
            background: #F0FDFA;
            border: 1px solid rgba(13, 148, 136, 0.35);
            border-left: 4px solid {PALETTE["teal"]};
            border-radius: 11px;
            padding: 0.65rem 0.9rem;
            color: {PALETTE["navy"]};
            font-size: 0.84rem;
            margin: 0.6rem 0 0.8rem 0;
            line-height: 1.42;
            box-shadow: 0 5px 14px rgba(13, 148, 136, 0.09);
        }}
        .insight-icon-wrap {{
            width: 30px;
            height: 30px;
            border-radius: 8px;
            background: #FFFFFF;
            border: 1px solid rgba(13, 148, 136, 0.28);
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
            border: 1px solid #F59E0B;
            border-left: 4px solid #D97706;
            border-radius: 10px;
            padding: 0.48rem 0.85rem;
            color: #78350F;
            font-size: 0.83rem;
            font-weight: 600;
            margin-bottom: 0.72rem;
            box-shadow: 0 4px 10px rgba(217, 119, 6, 0.10);
        }}

        /* Triage & Bed Capacity Meter (Page 8) */
        .triage-card {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.45);
            border-top: 4px solid {PALETTE["navy"]};
            border-radius: 13px;
            padding: 0.88rem 1.05rem;
            margin: 0.55rem 0 0.8rem 0;
            box-shadow: 0 8px 20px rgba(10, 28, 64, 0.09);
        }}
        .triage-badge {{
            display: inline-flex;
            align-items: center;
            gap: 0.4rem;
            border-radius: 999px;
            padding: 0.22rem 0.72rem;
            font-size: 0.76rem;
            font-weight: 700;
        }}

        /* Elevated Floating Chart Cards, Forms & DataFrames */
        div[data-testid="stPlotlyChart"] {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.42);
            border-radius: 14px;
            padding: 0.4rem 0.5rem 0.15rem 0.5rem;
            box-shadow: 0 9px 22px rgba(10, 28, 64, 0.09);
        }}
        div[data-testid="stDataFrame"] {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.42);
            border-radius: 12px;
            padding: 0.3rem;
            box-shadow: 0 7px 18px rgba(10, 28, 64, 0.08);
        }}
        div[data-testid="stForm"] {{
            background: #FFFFFF;
            border: 1px solid rgba(148, 163, 184, 0.45);
            border-radius: 14px;
            padding: 0.95rem 1.1rem;
            box-shadow: 0 8px 20px rgba(10, 28, 64, 0.09);
        }}
        div[data-testid="stPageLink"] a {{
            border-radius: 9px;
            border: 1px solid rgba(13, 148, 136, 0.35);
            background: #FFFFFF;
            padding: 0.34rem 0.62rem;
            font-size: 0.80rem;
            font-weight: 700;
            color: {PALETTE["navy"]};
            box-shadow: 0 4px 10px rgba(10, 28, 64, 0.07);
            transition: all 0.15s ease;
        }}
        div[data-testid="stPageLink"] a:hover {{
            border-color: {PALETTE["teal"]};
            background: linear-gradient(135deg, #E6F5F4, #CCFBF1);
            color: {PALETTE["teal_dark"]};
            transform: translateY(-2px);
            box-shadow: 0 8px 16px rgba(13, 148, 136, 0.18);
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
    dept_tag: str = "MEDISCOPE CLINICAL ANALYTICS",
) -> None:
    """Render a compact hospital header with a crisp Medical Plus (+) icon badge on every page."""
    plus_emblem = get_medical_plus_svg(size=28, bg_fill="#14B8A6", plus_fill="#FFFFFF")
    dept_icon = get_hospital_icon(icon_name, color="#99F6E4", size=12, stroke_width=2.2)
    badge_svg = get_hospital_icon("activity", color="#5EEAD4", size=13, stroke_width=2.2)
    badge_html = (
        f'<span class="mode-badge">{badge_svg}<span>{escape(mode_label)}</span></span>'
        if mode_label
        else ""
    )
    ecg_bg = (
        '<svg xmlns="http://www.w3.org/2000/svg" width="180" height="44" viewBox="0 0 180 44" '
        'fill="none" style="opacity:0.22;position:absolute;right:14px;bottom:4px;pointer-events:none;">'
        '<path d="M2 24H42L52 10L64 38L76 14L86 24H125L133 16L141 30L148 24H178" '
        'stroke="#5EEAD4" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
    )
    html = (
        '<div class="mediscope-header">'
        f"{ecg_bg}"
        '<div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:0.65rem; position:relative; z-index:1;">'
        '<div style="display:flex; align-items:center; gap:0.8rem;">'
        f'<div class="mediscope-plus-badge">{plus_emblem}</div>'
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
    """Render a compact high-pop hospital KPI metric card with an icon badge."""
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
    """Render a compact clinical section header card with an icon badge and status pill."""
    icon_svg = get_hospital_icon(icon_name, color=PALETTE["teal_dark"], size=15, stroke_width=2.1)
    sub_html = f'<p class="section-hdr-sub">{escape(subtitle)}</p>' if subtitle else ""
    tag_html = f'<span class="section-hdr-tag">{escape(tag)}</span>' if tag else ""
    html = (
        '<div class="section-hdr">'
        '<div class="section-hdr-left">'
        f'<div class="section-hdr-icon">{icon_svg}</div>'
        f'<div><div class="section-hdr-title">{escape(title)}</div>{sub_html}</div>'
        "</div>"
        f"{tag_html}"
        "</div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_plain_english_guide(
    heading: str,
    body: str,
    icon_name: str = "stethoscope",
) -> None:
    """Render a compact clinical plain-English explanation card with an SVG medical icon."""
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
    """Render a compact teal clinical governance or operational insight callout with an SVG icon."""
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
    """Render a compact hospital telemetry progress tile."""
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
