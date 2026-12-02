"""Page 5: Payment Analytics (RQ5)."""

from __future__ import annotations

import plotly.express as px
import streamlit as st

if not st.session_state.get("_nav_shell_active"):
    st.set_page_config(page_title="Payment Analytics | MediScope AI", page_icon="assets/mediscope_icon.svg", layout="wide")

from src.config import PALETTE
from src.dashboard_state import get_page_context, get_preaggregated_table
from src.eda import summarize_payment
from src.utils import (
    format_currency,
    format_number,
    inject_custom_css,
    render_active_filter_banner,
    render_kpi_card,
    render_page_header,
    render_plain_english_guide,
    render_section_header,
)
from src.visualizations import (
    _apply_mediscope_layout,
    plot_charges_by_payment,
    plot_payment_type_pie,
)


def main() -> None:
    if not st.session_state.get("_nav_shell_active"):
        inject_custom_css()

    filtered_df, filters_active, _, filter_summary = get_page_context()

    render_page_header(
        "Payment Analytics (RQ5)",
        "Primary payer mix, average hospital charges, length of stay, and secondary coverage patterns.",
        mode_label="Payer Coverage Mix",
        icon_name="receipt",
        dept_tag="WARD 05 • PAYER & INSURANCE",
    )
    render_active_filter_banner(filter_summary)

    if filtered_df.empty:
        st.warning("No discharge records match the selected filters.")
        return

    if not filters_active:
        pay_df = get_preaggregated_table("agg_payment.parquet")
        if pay_df is None:
            pay_df = summarize_payment(filtered_df)
    else:
        pay_df = summarize_payment(filtered_df)

    if not pay_df.empty:
        total_disch = float(pay_df["discharges"].sum())
        pub_disch = float(
            pay_df[pay_df["payment_typology_1"].isin(["Medicare", "Medicaid"])]["discharges"].sum()
        )
        pub_pct = (pub_disch / total_disch * 100.0) if total_disch > 0 else 0.0
        top_payer = pay_df.sort_values("discharges", ascending=False).iloc[0]
        highest_chg = pay_df.sort_values("avg_charges", ascending=False).iloc[0]

        p1, p2, p3 = st.columns(3)
        with p1:
            render_kpi_card(
                "Largest Primary Payer",
                str(top_payer["payment_typology_1"]),
                f"{format_number(top_payer['discharges'])} stays",
                icon_name="receipt",
                sub_icon="users",
            )
        with p2:
            render_kpi_card(
                "Public Coverage (Medicare + Medicaid)",
                f"{pub_pct:.1f}%",
                f"{format_number(pub_disch)} publicly insured stays",
                navy=True,
                icon_name="shield_check",
                sub_icon="hospital",
            )
        with p3:
            render_kpi_card(
                "Highest Avg Charge Payer",
                format_currency(float(highest_chg["avg_charges"])),
                f"{highest_chg['payment_typology_1']} (Avg Stay: {float(highest_chg['avg_los']):.1f}d)",
                icon_name="dollar_shield",
                sub_icon="clock",
            )
        st.write("")

    render_plain_english_guide(
        "Understanding Payer Categories (No Double-Counting)",
        "<code>Payment Typology 1</code> is each patient's <strong>primary insurance</strong> so shares always add up to 100%. "
        "Public programs (<strong>Medicare 39.4% + Medicaid 30.7%</strong>) cover ~70% of all stays. Secondary insurance "
        "(<code>Payment Typology 2</code>) is shown separately on the bottom-right chart.",
        icon_name="stethoscope",
    )

    render_section_header(
        "Primary Payer Mix & Billed Charges",
        "Compulsory RQ5 payer distribution alongside average hospital charges by insurance category",
        icon_name="receipt",
        tag="COMPULSORY CHART",
    )

    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(plot_payment_type_pie(pay_df), width="stretch")
    with c2:
        st.plotly_chart(plot_charges_by_payment(pay_df), width="stretch")

    render_section_header(
        "Primary Volume & Secondary Insurance Coverage",
        "Discharge counts across primary payers compared with secondary coverage (Payment Typology 2)",
        icon_name="dollar_shield",
        tag="COVERAGE DEPTH",
    )

    c3, c4 = st.columns(2)
    with c3:
        ordered_cnt = pay_df.sort_values("discharges", ascending=True)
        fig_cnt = px.bar(
            ordered_cnt,
            x="discharges",
            y="payment_typology_1",
            orientation="h",
            color_discrete_sequence=[PALETTE["teal"]],
        )
        _apply_mediscope_layout(
            fig_cnt,
            "Discharge Counts by Primary Payment Category",
            xaxis_title="Discharges",
            yaxis_title="Primary Payer",
            height=410,
        )
        st.plotly_chart(fig_cnt, width="stretch")

    with c4:
        sec_counts = filtered_df["payment_typology_2"].value_counts().reset_index()
        sec_counts.columns = ["secondary_payer", "discharges"]
        sec_counts["secondary_payer"] = sec_counts["secondary_payer"].astype(str)
        fig_sec = px.bar(
            sec_counts.head(10),
            x="secondary_payer",
            y="discharges",
            color_discrete_sequence=[PALETTE["navy"]],
        )
        _apply_mediscope_layout(
            fig_sec,
            "Secondary Payment Field (Payment Typology 2)",
            xaxis_title="Secondary Payer ('None' = Single-Payer Stay)",
            yaxis_title="Discharges",
            height=410,
        )
        st.plotly_chart(fig_sec, width="stretch")

    render_section_header(
        "Primary Payment Category Metrics",
        "Complete payer-level discharge volume, length of stay, and financial averages",
        icon_name="clipboard",
        tag="CSV EXPORT",
    )
    st.dataframe(pay_df.round(2), width="stretch")
    st.download_button(
        "Download Payment Summary (CSV)",
        data=pay_df.to_csv(index=False).encode("utf-8"),
        file_name="mediscope_payment_summary.csv",
        mime="text/csv",
        icon=":material/download:",
    )


main()
