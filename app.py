"""MediScope AI — Main Streamlit Application Shell with Persistent Navigation & Filters."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="MediScope AI | Hospital Inpatient Command Center",
    page_icon="assets/mediscope_icon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

from src.config import PALETTE
from src.dashboard_state import (
    apply_global_filters,
    get_dashboard_dataframe,
    get_full_eda_summary,
    get_page_context,
)
from src.eda import compute_core_kpis
from src.utils import (
    LOGO_ICON_PATH,
    LOGO_SIDEBAR_PATH,
    format_currency,
    format_number,
    get_hospital_icon,
    inject_custom_css,
    render_active_filter_banner,
    render_insight_box,
    render_kpi_card,
    render_page_header,
    render_plain_english_guide,
    render_pulse_tile,
    render_section_header,
    render_telemetry_ribbon,
)


def _render_quick_ward_tile(
    page_path: str,
    stat_pill: str,
    title: str,
    short_sub: str,
    svg_icon: str,
    material_icon: str,
    navy: bool = False,
) -> None:
    """Render a compact, high-pop quick-launch hospital ward tile + clickable page link."""
    cls = "quick-ward navy" if navy else "quick-ward"
    icon_color = PALETTE["navy"] if navy else PALETTE["teal_dark"]
    icon_html = get_hospital_icon(svg_icon, color=icon_color, size=16, stroke_width=2.1)
    st.markdown(
        f'<div class="{cls}">'
        '<div class="quick-ward-top">'
        f'<div class="quick-ward-icon">{icon_html}</div>'
        f'<span class="quick-ward-pill">{stat_pill}</span>'
        "</div>"
        f'<div class="quick-ward-title">{title}</div>'
        f'<p class="quick-ward-sub">{short_sub}</p>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.page_link(page_path, label=f"Open {title}", icon=material_icon, width="stretch")


def render_home_page() -> None:
    """Render the MediScope AI compact Hospital Command Center."""
    filtered_df, filters_active, mode, filter_summary = get_page_context()

    mode_label = (
        "Full Local (2.09M)"
        if mode == "full_local"
        else "Cloud Mode (2.09M + 80K)"
    )
    render_page_header(
        "MediScope AI — Hospital Command Center",
        "NYS SPARCS De-Identified Inpatient Analytics & Bed-Day Intelligence (2021)",
        mode_label=mode_label,
        icon_name="hospital",
        dept_tag="CLINICAL COMMAND HUB",
    )
    render_active_filter_banner(filter_summary)

    if filtered_df.empty:
        st.warning(
            "No discharge records match your active sidebar filters. Click **Reset All Filters** in the sidebar."
        )
        return

    summary = get_full_eda_summary()
    kpis = summary["kpis"] if (not filters_active and summary) else compute_core_kpis(filtered_df)

    render_telemetry_ribbon(
        [
            ("database", "Registry", "NYS SPARCS 2021"),
            ("bed", "Stays", format_number(kpis["total_discharges"])),
            ("ambulance", "ED Intake", f"{kpis['ed_pct']:.1f}%"),
            ("building", "Network", f"{kpis['unique_facilities']} Hospitals / {kpis['unique_counties']} Counties"),
            ("brain_ai", "AI Model", "CatBoost LOS"),
        ]
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Inpatient Stays",
            format_number(kpis["total_discharges"]),
            f"ED Admissions: {kpis['ed_pct']:.1f}%",
            icon_name="bed",
            sub_icon="ambulance",
        )
    with c2:
        render_kpi_card(
            "Mean / Median Stay",
            f"{kpis['avg_los']:.2f}d / {kpis['median_los']:.1f}d",
            f"Range: {int(kpis['min_los'])}–{int(kpis['max_los'])} days",
            navy=True,
            icon_name="clock",
            sub_icon="activity",
        )
    with c3:
        render_kpi_card(
            "Avg Hospital Charges",
            format_currency(kpis["avg_charges"]),
            f"Median: {format_currency(kpis['median_charges'])}",
            icon_name="dollar_shield",
            sub_icon="receipt",
        )
    with c4:
        render_kpi_card(
            "Hospitals & Counties",
            f"{kpis['unique_facilities']} / {kpis['unique_counties']}",
            f"Cost/Day: {format_currency(kpis['avg_cost_per_day'])}",
            navy=True,
            icon_name="hospital",
            sub_icon="building",
        )

    st.write("")
    p1, p2, p3 = st.columns(3)
    with p1:
        render_pulse_tile(
            "Emergency Dept. Share",
            f"{kpis['ed_pct']:.1f}%",
            pct=kpis["ed_pct"],
            note="Arrivals through Emergency Dept.",
            icon_name="ambulance",
        )
    with p2:
        render_pulse_tile(
            "Surgical Caseload",
            f"{kpis['surgical_pct']:.1f}%",
            pct=kpis["surgical_pct"],
            note=f"{100.0 - kpis['surgical_pct']:.1f}% medical admissions",
            icon_name="medical_kit",
            bar_color="linear-gradient(90deg, #10234B, #3B82F6)",
        )
    with p3:
        cost_bar_pct = min(100.0, (kpis["avg_cost_per_day"] / 8000.0) * 100.0)
        render_pulse_tile(
            "Daily Cost Intensity",
            f"{format_currency(kpis['avg_cost_per_day'])}/d",
            pct=cost_bar_pct,
            note=f"Charge-to-Cost: {kpis['avg_charge_to_cost']:.2f}x",
            icon_name="heart_pulse",
        )

    render_section_header(
        "Quick Ward Access",
        "One-click jump to any clinical, financial, hospital, or AI forecasting module",
        icon_name="cross",
        tag="8 MODULES",
    )

    modules = [
        ("pages/1_Overview.py", "WARD 01", "Executive Overview", "KPIs & admission mix", "chart", ":material/bar_chart:", False),
        ("pages/2_Diagnosis_Analytics.py", "WARD 02 • RQ1", "Diagnosis Analytics", "Longest stays & volume", "clipboard", ":material/medical_services:", True),
        ("pages/3_Financial_Analytics.py", "WARD 03 • RQ2/3", "Financial Analytics", "Charges by severity & age", "dollar_shield", ":material/payments:", False),
        ("pages/4_Hospital_Performance.py", "WARD 04 • RQ4", "Hospital Performance", "Facility × county heatmap", "hospital", ":material/local_hospital:", True),
        ("pages/5_Payment_Analytics.py", "WARD 05 • RQ5", "Payment Analytics", "Payer mix & coverage", "receipt", ":material/receipt_long:", False),
        ("pages/6_Length_of_Stay.py", "WARD 06", "Length of Stay", "Stay curve & acuity", "bed", ":material/schedule:", True),
        ("pages/7_ML_Performance.py", "WARD 07", "ML Performance", "CatBoost & fairness", "brain_ai", ":material/monitoring:", False),
        ("pages/8_LOS_Predictor.py", "WARD 08 • AI", "LOS Predictor", "Live bed-day forecast", "gauge", ":material/model_training:", True),
    ]

    row1 = st.columns(4, gap="small")
    for idx in range(4):
        path, pill, title, sub, svg_ic, mat_ic, is_navy = modules[idx]
        with row1[idx]:
            _render_quick_ward_tile(path, pill, title, sub, svg_ic, mat_ic, navy=is_navy)

    st.write("")
    row2 = st.columns(4, gap="small")
    for idx in range(4):
        path, pill, title, sub, svg_ic, mat_ic, is_navy = modules[idx + 4]
        with row2[idx]:
            _render_quick_ward_tile(path, pill, title, sub, svg_ic, mat_ic, navy=is_navy)

    render_plain_english_guide(
        "Quick Tip",
        "Use the left <strong>Global Cohort Filters</strong> to slice by county, hospital, age, severity, or diagnosis—filters stay active across every ward.",
        icon_name="stethoscope",
    )

    render_insight_box(
        "Governance & Clinical Disclaimer",
        "De-identified 2021 NYS SPARCS data for hospital bed-capacity planning only—never individual clinical decisions.",
        icon_name="shield_check",
    )


def main() -> None:
    inject_custom_css()
    if LOGO_SIDEBAR_PATH.exists() and LOGO_ICON_PATH.exists():
        st.logo(str(LOGO_SIDEBAR_PATH), icon_image=str(LOGO_ICON_PATH))

    # Mark shell active so subpages reuse persistent filters and skip duplicate page_config
    st.session_state["_nav_shell_active"] = True

    df, mode = get_dashboard_dataframe()
    apply_global_filters(df, mode)

    pages = [
        st.Page(render_home_page, title="Command Hub", icon=":material/local_hospital:", default=True),
        st.Page("pages/1_Overview.py", title="1. Executive Overview", icon=":material/bar_chart:"),
        st.Page("pages/2_Diagnosis_Analytics.py", title="2. Diagnosis Analytics", icon=":material/medical_services:"),
        st.Page("pages/3_Financial_Analytics.py", title="3. Financial Analytics", icon=":material/payments:"),
        st.Page("pages/4_Hospital_Performance.py", title="4. Hospital Performance", icon=":material/domain:"),
        st.Page("pages/5_Payment_Analytics.py", title="5. Payment Analytics", icon=":material/receipt_long:"),
        st.Page("pages/6_Length_of_Stay.py", title="6. Length of Stay", icon=":material/bed:"),
        st.Page("pages/7_ML_Performance.py", title="7. ML Performance", icon=":material/psychology:"),
        st.Page("pages/8_LOS_Predictor.py", title="8. LOS Predictor", icon=":material/monitor_heart:"),
    ]
    nav = st.navigation(pages)
    nav.run()


if __name__ == "__main__":
    main()
