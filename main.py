import streamlit as st
from functions import (
    load_data,
    kpi_metrics,
    chart_stacked_country,
    chart_donut_category,
    chart_events_by_month,
    chart_heatmap,
)

PATH_2025 = r"C:\Users\Admin\Desktop\BUSADI\BUSADI Events 2025.csv"
PATH_2026 = r"C:\Users\Admin\Desktop\BUSADI\BUSADI Events 2026.csv"

NAVY = "#002147"
GOLD = "#FFD100"


def main():
    st.set_page_config(
        page_title="BUSADI International Engagement",
        layout="wide",
        initial_sidebar_state="collapsed",
    )

    st.markdown(f"""
        <style>
            .main {{ background-color: #f8f7f4; }}
            .block-container {{ padding-top: 1rem; padding-bottom: 1rem; }}
            .header-bar {{
                background-color: {NAVY};
                padding: 16px 24px;
                border-radius: 10px;
                margin-bottom: 1rem;
            }}
            .header-title {{
                color: {GOLD};
                font-size: 22px;
                font-weight: 600;
                margin: 0;
            }}
            .header-sub {{
                color: rgba(255,255,255,0.6);
                font-size: 13px;
                margin: 0;
            }}
            .kpi-card {{
                background-color: {NAVY};
                border-radius: 10px;
                padding: 16px 20px;
                text-align: center;
            }}
            .kpi-value {{
                color: {GOLD};
                font-size: 32px;
                font-weight: 700;
                margin: 0;
            }}
            .kpi-label {{
                color: rgba(255,255,255,0.65);
                font-size: 13px;
                margin: 0;
            }}
            .chart-card {{
                background-color: white;
                border-radius: 10px;
                padding: 16px;
                border: 0.5px solid #e0ddd8;
            }}
            .chart-title {{
                font-size: 13px;
                font-weight: 600;
                color: #555;
                margin-bottom: 8px;
            }}
        </style>
    """, unsafe_allow_html=True)

    df = load_data(PATH_2025, PATH_2026)
    metrics = kpi_metrics(df)

    st.markdown(f"""
        <div class="header-bar">
            <p class="header-title">BUSADI International Engagement Dashboard</p>
            <p class="header-sub">UNSW Business School &nbsp;·&nbsp; 2025–2026</p>
        </div>
    """, unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(f"""<div class="kpi-card">
            <p class="kpi-value">{metrics['events_2025']}</p>
            <p class="kpi-label">2025 Events</p></div>""", unsafe_allow_html=True)
    with k2:
        st.markdown(f"""<div class="kpi-card">
            <p class="kpi-value">{metrics['events_2026']}</p>
            <p class="kpi-label">2026 Events</p></div>""", unsafe_allow_html=True)
    with k3:
        st.markdown(f"""<div class="kpi-card">
            <p class="kpi-value">{metrics['countries']}</p>
            <p class="kpi-label">Countries</p></div>""", unsafe_allow_html=True)
    with k4:
        st.markdown(f"""<div class="kpi-card">
            <p class="kpi-value">{metrics['partners']}</p>
            <p class="kpi-label">Partners</p></div>""", unsafe_allow_html=True)

    st.markdown("<div style='margin-top:1rem'></div>", unsafe_allow_html=True)

    top_left, top_right = st.columns([1.4, 1])
    with top_left:
        st.markdown('<div class="chart-title">Events by country — local vs overseas</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_stacked_country(df), use_container_width=True)
    with top_right:
        st.markdown('<div class="chart-title">Events by category</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_donut_category(df), use_container_width=True)

    bot_left, bot_right = st.columns(2)
    with bot_left:
        st.markdown('<div class="chart-title">Event locations</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_heatmap(df), use_container_width=True)
    with bot_right:
        st.markdown('<div class="chart-title">Events by month — 2025 vs 2026</div>', unsafe_allow_html=True)
        st.plotly_chart(chart_events_by_month(df), use_container_width=True)


if __name__ == "__main__":
    main()