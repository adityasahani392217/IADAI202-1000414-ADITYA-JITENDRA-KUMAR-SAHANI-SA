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
    get_ai_assistant_svg,
    get_bed_monitor_svg,
    get_hospital_icon,
    inject_custom_css,
    render_active_filter_banner,
    render_insight_box,
    render_kpi_card,
    render_page_header,
    render_section_header,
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
    """Render a compact, high-pop quick-launch hospital ward tile with single-side border."""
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
    """Render the MediScope AI Clinical AI Studio & Hospital Command Center."""
    filtered_df, filters_active, mode, filter_summary = get_page_context()

    mode_label = (
        "Full Local (2.09M)"
        if mode == "full_local"
        else "Cloud Mode (2.09M + 80K)"
    )
    render_page_header(
        "MediScope AI — Clinical Intelligence Hub",
        "NYS SPARCS De-Identified Inpatient Analytics & CatBoost Bed-Day Forecasting (2021)",
        mode_label=mode_label,
        icon_name="brain_ai",
        dept_tag="MEDISCOPE AI • HOSPITAL COMMAND",
    )
    render_active_filter_banner(filter_summary)

    if filtered_df.empty:
        st.warning(
            "No discharge records match your active sidebar filters. Click **Reset All Filters** in the sidebar."
        )
        return

    summary = get_full_eda_summary()
    kpis = summary["kpis"] if (not filters_active and summary) else compute_core_kpis(filtered_df)

    # 3-Panel Clinical AI Studio Grid (inspired by studio dashboard architecture)
    bed_svg = get_bed_monitor_svg(kpis["avg_los"], kpis["median_los"])
    ai_svg = get_ai_assistant_svg(size=96)
    shield_svg = get_hospital_icon("shield_check", color="#0D9488", size=34, stroke_width=1.9)
    ai_msg = (
        f"Across <strong>{format_number(kpis['total_discharges'])}</strong> inpatient stays, "
        f"<strong>{kpis['ed_pct']:.1f}%</strong> enter through the Emergency Dept. "
        f"Typical patients leave in <strong>{kpis['median_los']:.1f}d</strong> (median), "
        f"while complex care pulls the mean to <strong>{kpis['avg_los']:.2f}d</strong>."
    )
    stay_pct = min(100, max(10, int((kpis["avg_los"] / 12.0) * 100)))

    st.markdown(
        f'<div class="studio-grid">'
        # Panel 1: Bed Telemetry Monitor
        '<div class="studio-panel">'
        '<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.35rem;">'
        '<span class="eyebrow">Bed Telemetry</span>'
        f'<span style="font-size:0.74rem;font-weight:700;color:#475569;">{kpis["ed_pct"]:.1f}% ED intake</span>'
        "</div>"
        f"{bed_svg}"
        f'<div class="soft-bar"><div class="soft-fill" style="width:{stay_pct}%;"></div></div>'
        "</div>"
        # Panel 2: MediScope AI Clinical Assistant
        '<div class="studio-panel ai-navy">'
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;">'
        '<span class="eyebrow">MediScope AI Clinical Coach</span>'
        '<span style="background:#E6F5F4;color:#0F766E;font-size:0.68rem;font-weight:800;padding:2px 8px;border-radius:99px;">CatBoost Active</span>'
        "</div>"
        '<div style="display:flex;align-items:center;gap:0.85rem;margin:0.35rem 0;">'
        f'<div style="flex:0 0 96px;text-align:center;">{ai_svg}</div>'
        '<div style="background:#F1F7FA;border-radius:14px;padding:0.7rem 0.85rem;font-size:0.81rem;line-height:1.4;color:#0F172A;flex:1;">'
        '<div style="font-weight:800;color:#0F766E;margin-bottom:0.15rem;">MediScope AI Insight:</div>'
        f"{ai_msg}"
        "</div></div>"
        '<div style="border-top:1px solid #E2E8F0;padding-top:0.42rem;">'
        '<div style="display:flex;justify-content:space-between;font-size:0.74rem;font-weight:700;color:#10234B;">'
        '<span>MAE Improvement vs. Mean Baseline</span><span style="color:#0D9488;">+28.8% (3.25d MAE)</span>'
        "</div>"
        '<div class="soft-bar"><div class="soft-fill" style="width:76%;"></div></div>'
        "</div></div>"
        # Panel 3: AI Triage & Validation Vault
        '<div class="studio-panel" style="text-align:center;align-items:center;">'
        '<div style="display:flex;justify-content:space-between;width:100%;align-items:center;">'
        '<span class="eyebrow">AI Triage Vault</span>'
        '<span style="font-size:0.74rem;font-weight:700;color:#475569;">4/4 validated</span>'
        "</div>"
        f'<div style="width:62px;height:62px;border-radius:18px;background:#E6F5F4;display:flex;align-items:center;justify-content:center;margin:0.25rem auto;">{shield_svg}</div>'
        '<div style="width:100%;">'
        '<div style="font-size:0.86rem;font-weight:800;color:#10234B;margin-bottom:0.22rem;">Zero-Leakage CatBoost Engine</div>'
        '<div style="font-size:0.73rem;color:#475569;margin-bottom:0.42rem;">418,897 unseen test stays audited</div>'
        '<div style="display:flex;justify-content:center;flex-wrap:wrap;gap:4px;font-size:0.68rem;font-weight:700;">'
        '<span style="padding:2px 8px;border-radius:99px;background:#E6F5F4;color:#0F766E;">EDA</span>'
        '<span style="padding:2px 8px;border-radius:99px;background:#E6F5F4;color:#0F766E;">RQ1–RQ5</span>'
        '<span style="padding:2px 8px;border-radius:99px;background:#EEF2FF;color:#10234B;">Fairness</span>'
        '<span style="padding:2px 8px;border-radius:99px;background:#E6F5F4;color:#0F766E;">Triage AI</span>'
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
        "Jump directly to any clinical, financial, hospital benchmark, or AI prediction module",
        icon_name="cross",
        tag="8 CLINICAL WARDS",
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
