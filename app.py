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


def _render_dept_module_card(
    page_path: str,
    dept_code: str,
    stat_pill: str,
    title: str,
    description: str,
    svg_icon: str,
    material_icon: str,
    navy: bool = False,
) -> None:
    """Render a glassmorphic hospital department bento card paired with a native page link."""
    cls = "dept-card navy" if navy else "dept-card"
    icon_color = PALETTE["navy"] if navy else PALETTE["teal_dark"]
    icon_html = get_hospital_icon(svg_icon, color=icon_color, size=19, stroke_width=2.1)
    st.markdown(
        f'<div class="{cls}">'
        '<div class="dept-card-hdr">'
        '<div class="dept-card-title-wrap">'
        f'<div class="dept-icon-pill">{icon_html}</div>'
        f'<div class="dept-card-title">{title}</div>'
        "</div>"
        '<div class="dept-badges">'
        f'<span class="dept-stat-pill">{stat_pill}</span>'
        f'<span class="dept-code-tag">{dept_code}</span>'
        "</div></div>"
        f'<p class="dept-card-desc">{description}</p>'
        "</div>",
        unsafe_allow_html=True,
    )
    st.page_link(page_path, label=f"Enter {title}", icon=material_icon, width="stretch")


def render_home_page() -> None:
    """Render the MediScope AI Hospital Command Center landing hub."""
    filtered_df, filters_active, mode, filter_summary = get_page_context()

    mode_label = (
        "Full Local Dataset (2.09M Records)"
        if mode == "full_local"
        else "Cloud Telemetry (2.09M Aggregated + 80K Sample)"
    )
    render_page_header(
        "MediScope AI — Hospital Inpatient Command Center",
        "New York State SPARCS De-Identified Inpatient Analytics & Bed-Capacity Intelligence (2021)",
        mode_label=mode_label,
        icon_name="hospital",
        dept_tag="CLINICAL COMMAND HUB • LIVE TELEMETRY",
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
            ("bed", "Cohort Stays", format_number(kpis["total_discharges"])),
            ("ambulance", "ED Intake", f"{kpis['ed_pct']:.1f}%"),
            ("building", "Hospital Network", f"{kpis['unique_facilities']} Sites / {kpis['unique_counties']} Counties"),
            ("brain_ai", "Forecast Engine", "CatBoost LOS Pipeline"),
        ]
    )

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        render_kpi_card(
            "Total Inpatient Discharges",
            format_number(kpis["total_discharges"]),
            f"ED Admissions: {kpis['ed_pct']:.1f}%",
            icon_name="bed",
            sub_icon="ambulance",
        )
    with c2:
        render_kpi_card(
            "Avg vs. Typical Stay (Mean / Median)",
            f"{kpis['avg_los']:.2f}d / {kpis['median_los']:.1f}d",
            f"Range: {int(kpis['min_los'])}–{int(kpis['max_los'])} days",
            navy=True,
            icon_name="clock",
            sub_icon="activity",
        )
    with c3:
        render_kpi_card(
            "Average Hospital Charges",
            format_currency(kpis["avg_charges"]),
            f"Typical (Median): {format_currency(kpis['median_charges'])}",
            icon_name="dollar_shield",
            sub_icon="receipt",
        )
    with c4:
        render_kpi_card(
            "Hospitals & Counties",
            f"{kpis['unique_facilities']} / {kpis['unique_counties']}",
            f"Avg Cost/Day: {format_currency(kpis['avg_cost_per_day'])}",
            navy=True,
            icon_name="hospital",
            sub_icon="building",
        )

    st.write("")
    p1, p2, p3 = st.columns(3)
    with p1:
        render_pulse_tile(
            "Emergency Dept. Intake Share",
            f"{kpis['ed_pct']:.1f}%",
            pct=kpis["ed_pct"],
            note="Share of inpatient stays arriving via Emergency Department",
            icon_name="ambulance",
        )
    with p2:
        render_pulse_tile(
            "Surgical vs. Medical Caseload",
            f"{kpis['surgical_pct']:.1f}% Surgical",
            pct=kpis["surgical_pct"],
            note=f"{100.0 - kpis['surgical_pct']:.1f}% non-surgical / medical inpatient management",
            icon_name="medical_kit",
            bar_color="linear-gradient(90deg, #10234B, #3B82F6)",
        )
    with p3:
        cost_bar_pct = min(100.0, (kpis["avg_cost_per_day"] / 8000.0) * 100.0)
        render_pulse_tile(
            "Daily Hospital Cost Intensity",
            f"{format_currency(kpis['avg_cost_per_day'])} / day",
            pct=cost_bar_pct,
            note=f"Charge-to-Cost markup ratio: {kpis['avg_charge_to_cost']:.2f}x",
            icon_name="heart_pulse",
        )

    render_plain_english_guide(
        "Clinical Orientation Guide",
        "Use the persistent <strong>Global Cohort Filters</strong> in the left hospital station sidebar to slice discharges by county, facility, age group, gender, illness severity, or diagnosis category—filters stay synced across every ward module. "
        "Note that <strong>Median Stay</strong> (3.0 days) captures the typical patient, while <strong>Mean Stay</strong> (5.75 days) reflects complex ICU, oncology, and behavioral health admissions.",
        icon_name="stethoscope",
    )

    render_section_header(
        "Hospital Analytics Departments",
        "Launch any specialized clinical, financial, operational, or AI bed-forecasting module",
        icon_name="hospital",
        tag="8 CLINICAL WARDS",
    )

    modules = [
        ("pages/1_Overview.py", "WARD 01", f"{format_number(kpis['total_discharges'])} Stays", "Executive Overview", "Statewide discharge telemetry, admission channels, and medical vs. surgical caseload.", "chart", ":material/bar_chart:", False),
        ("pages/2_Diagnosis_Analytics.py", "WARD 02", "RQ1 • CCSR Codes", "Diagnosis Analytics", "Longest average hospital stays, top high-volume conditions, and severity mix by CCSR code.", "clipboard", ":material/medical_services:", True),
        ("pages/3_Financial_Analytics.py", "WARD 03", "RQ2 & RQ3", "Financial Analytics", "Charges vs. costs across illness severity tiers, patient age brackets, and gender.", "dollar_shield", ":material/payments:", False),
        ("pages/4_Hospital_Performance.py", "WARD 04", f"RQ4 • {kpis['unique_facilities']} Sites", "Hospital Performance", "Facility × county average stay heatmap, regional bed-days, and ED intake share.", "hospital", ":material/local_hospital:", True),
        ("pages/5_Payment_Analytics.py", "WARD 05", "RQ5 • Payer Mix", "Payment Analytics", "Primary insurance mix (Medicare, Medicaid, Private) and secondary coverage patterns.", "receipt", ":material/receipt_long:", False),
        ("pages/6_Length_of_Stay.py", "WARD 06", f"{kpis['median_los']:.1f}d Median", "Length of Stay", "Stay-duration distribution curve, right-skewness, and acuity-level bed demand.", "bed", ":material/schedule:", True),
        ("pages/7_ML_Performance.py", "WARD 07", "3.25d Test MAE", "ML Performance", "CatBoost benchmark validation, permutation drivers, residuals, and fairness audit.", "brain_ai", ":material/monitoring:", False),
        ("pages/8_LOS_Predictor.py", "WARD 08", "Triage Engine", "LOS Triage Predictor", "Interactive admission bed-day forecasting with one-click clinical patient presets.", "gauge", ":material/model_training:", True),
    ]

    col_a, col_b = st.columns(2, gap="medium")
    for idx, (path, code, stat_pill, title, desc, svg_ic, mat_ic, is_navy) in enumerate(modules):
        target_col = col_a if idx % 2 == 0 else col_b
        with target_col:
            _render_dept_module_card(path, code, stat_pill, title, desc, svg_ic, mat_ic, navy=is_navy)
            st.write("")

    render_insight_box(
        "Governance & Clinical Disclaimer",
        "All analytics use de-identified 2021 New York State SPARCS inpatient records. "
        "Predicted Length of Stay values support hospital bed capacity and staffing planning only—never individual clinical decisions.",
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
