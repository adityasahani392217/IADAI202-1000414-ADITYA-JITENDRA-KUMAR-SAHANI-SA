"""MediScope AI — Main Streamlit Application Shell with Persistent Navigation & Filters."""

from __future__ import annotations

import streamlit as st

st.set_page_config(
    page_title="MediScope AI | Hospital Inpatient Command Center",
    page_icon="assets/mediscope_icon.svg",
    layout="wide",
    initial_sidebar_state="expanded",
)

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
    get_bed_monitor_svg,
    get_doctor_nurse_svg,
    get_hospital_icon,
    inject_custom_css,
    render_active_filter_banner,
    render_insight_box,
    render_kpi_card,
    render_page_header,
    render_section_header,
)


def render_home_page() -> None:
    """Render the MediScope AI compact Clinical AI Studio & Hospital Command Hub."""
    filtered_df, filters_active, mode, filter_summary = get_page_context()

    mode_label = (
        "Full Local (2.09M)"
        if mode == "full_local"
        else "Cloud Mode (2.09M + 80K)"
    )
    render_page_header(
        "MediScope AI — Clinical Intelligence Hub",
        "NYS SPARCS Inpatient Analytics & CatBoost Bed-Day Forecasting (2021)",
        mode_label=mode_label,
        icon_name="brain_ai",
        dept_tag="MEDISCOPE AI • CARE COMMAND",
    )
    render_active_filter_banner(filter_summary)

    if filtered_df.empty:
        st.warning(
            "No discharge records match your active sidebar filters. Click **Reset All Filters** in the sidebar."
        )
        return

    summary = get_full_eda_summary()
    kpis = summary["kpis"] if (not filters_active and summary) else compute_core_kpis(filtered_df)

    # 3-Panel Clinical AI Studio Grid with Doctor & Nurse Care Team
    bed_svg = get_bed_monitor_svg(kpis["avg_los"], kpis["median_los"])
    care_team_svg = get_doctor_nurse_svg(width=156, height=104)
    shield_svg = get_hospital_icon("shield_check", color="#0D9488", size=30, stroke_width=1.9)
    ai_msg = (
        f"<strong>{format_number(kpis['total_discharges'])}</strong> stays • "
        f"<strong>{kpis['ed_pct']:.1f}%</strong> ED intake • "
        f"Median stay <strong>{kpis['median_los']:.1f}d</strong> (Mean <strong>{kpis['avg_los']:.2f}d</strong>)."
    )
    stay_pct = min(100, max(10, int((kpis["avg_los"] / 12.0) * 100)))

    st.markdown(
        f'<div class="studio-grid">'
        # Panel 1: Bed Telemetry Monitor
        '<div class="studio-panel">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.25rem;">'
        '<span class="eyebrow">Bed Telemetry</span>'
        f'<span style="font-size:0.72rem;font-weight:700;color:#475569;">{kpis["ed_pct"]:.1f}% ED</span>'
        "</div>"
        f"{bed_svg}"
        f'<div class="soft-bar"><div class="soft-fill" style="width:{stay_pct}%;"></div></div>'
        "</div>"
        # Panel 2: Doctor & Nurse Clinical Care Team + AI Coach
        '<div class="studio-panel ai-navy">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">'
        '<span class="eyebrow">Doctor &amp; Nurse AI Copilot</span>'
        '<span style="background:#E6F5F4;color:#0F766E;font-size:0.66rem;font-weight:800;padding:2px 8px;border-radius:99px;">CatBoost Ready</span>'
        "</div>"
        '<div style="display:flex;align-items:center;gap:0.75rem;margin:0.25rem 0;">'
        f'<div style="flex:0 0 156px;text-align:center;">{care_team_svg}</div>'
        '<div style="background:#F1F7FA;border-radius:12px;padding:0.6rem 0.78rem;font-size:0.80rem;line-height:1.38;color:#0F172A;flex:1;">'
        '<div style="font-weight:800;color:#0F766E;margin-bottom:0.12rem;">Clinical Brief:</div>'
        f"{ai_msg}"
        "</div></div>"
        '<div style="border-top:1px solid #E2E8F0;padding-top:0.35rem;">'
        '<div style="display:flex;justify-content:space-between;font-size:0.72rem;font-weight:700;color:#10234B;">'
        '<span>LOS Model Gain vs. Mean Baseline</span><span style="color:#0D9488;">+28.8% (3.25d MAE)</span>'
        "</div>"
        '<div class="soft-bar"><div class="soft-fill" style="width:76%;"></div></div>'
        "</div></div>"
        # Panel 3: AI Triage & Validation Vault
        '<div class="studio-panel" style="text-align:center;align-items:center;">'
        '<div style="display:flex;justify-content:space-between;width:100%;align-items:center;">'
        '<span class="eyebrow">AI Triage Vault</span>'
        '<span style="font-size:0.72rem;font-weight:700;color:#475569;">4/4 active</span>'
        "</div>"
        f'<div style="width:52px;height:52px;border-radius:15px;background:#E6F5F4;display:flex;align-items:center;justify-content:center;margin:0.15rem auto;">{shield_svg}</div>'
        '<div style="width:100%;">'
        '<div style="font-size:0.84rem;font-weight:800;color:#10234B;margin-bottom:0.12rem;">Zero-Leakage CatBoost</div>'
        '<div style="font-size:0.71rem;color:#475569;margin-bottom:0.34rem;">418,897 test stays audited</div>'
        '<div style="display:flex;justify-content:center;flex-wrap:wrap;gap:4px;font-size:0.66rem;font-weight:700;">'
        '<span style="padding:2px 7px;border-radius:99px;background:#E6F5F4;color:#0F766E;">EDA</span>'
        '<span style="padding:2px 7px;border-radius:99px;background:#E6F5F4;color:#0F766E;">RQ1–RQ5</span>'
        '<span style="padding:2px 7px;border-radius:99px;background:#EEF2FF;color:#10234B;">Fairness</span>'
        '<span style="padding:2px 7px;border-radius:99px;background:#E6F5F4;color:#0F766E;">Triage</span>'
        "</div></div></div>"
        "</div>",
        unsafe_allow_html=True,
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

    render_section_header(
        "Quick Ward Access",
        "Click any hospital ward button below to open its interactive analytics or AI predictor",
        icon_name="cross",
        tag="8 WARDS",
    )

    modules = [
        ("pages/1_Overview.py", "1. Executive Overview", ":material/bar_chart:", "Statewide KPIs & admission mix"),
        ("pages/2_Diagnosis_Analytics.py", "2. Diagnosis Analytics", ":material/medical_services:", "Longest stays & top conditions (RQ1)"),
        ("pages/3_Financial_Analytics.py", "3. Financial Analytics", ":material/payments:", "Charges by severity, age & gender (RQ2/3)"),
        ("pages/4_Hospital_Performance.py", "4. Hospital Performance", ":material/local_hospital:", "Facility × county heatmap (RQ4)"),
        ("pages/5_Payment_Analytics.py", "5. Payment Analytics", ":material/receipt_long:", "Payer mix & coverage (RQ5)"),
        ("pages/6_Length_of_Stay.py", "6. Length of Stay", ":material/schedule:", "Stay curve & acuity breakdown"),
        ("pages/7_ML_Performance.py", "7. ML Performance", ":material/monitoring:", "CatBoost validation & fairness"),
        ("pages/8_LOS_Predictor.py", "8. LOS Predictor", ":material/model_training:", "Live admission bed-day forecast"),
    ]

    row1 = st.columns(4, gap="small")
    for idx in range(4):
        path, title, mat_ic, tip = modules[idx]
        with row1[idx]:
            st.page_link(path, label=title, icon=mat_ic, help=tip, width="stretch")

    row2 = st.columns(4, gap="small")
    for idx in range(4):
        path, title, mat_ic, tip = modules[idx + 4]
        with row2[idx]:
            st.page_link(path, label=title, icon=mat_ic, help=tip, width="stretch")

    render_insight_box(
        "Clinical Governance & Quick Filter Tip",
        "Use the left <strong>Global Cohort Filters</strong> to slice by county, hospital, age, severity, or diagnosis across every ward. "
        "All outputs use de-identified 2021 NYS SPARCS data for hospital bed-capacity planning only.",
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
