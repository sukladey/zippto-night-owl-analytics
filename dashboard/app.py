
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# ZIPTTO NIGHT OWL | DECISION PORTAL
# Responsive portal + high-contrast light/dark appearance
# ============================================================

st.set_page_config(
    page_title="Zippto Night Owl | Decision Portal",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
LAUNCH_DATE = pd.Timestamp("2026-09-28")
NIGHT_STORES_PER_CITY = 4
DEFAULT_FIXED_COST = 2300.0

# ============================================================
# THEME STATE
# ============================================================

if "appearance" not in st.session_state:
    st.session_state.appearance = "Light"

appearance = st.session_state.appearance
DARK = appearance == "Dark"

THEME = {
    "bg": "#101827" if DARK else "#F2F6FC",
    "surface": "#182438" if DARK else "#FFFFFF",
    "surface2": "#22334B" if DARK else "#EAF1FA",
    "sidebar": "#0B1423" if DARK else "#FFFFFF",
    "text": "#F3F7FF" if DARK else "#172B4D",
    "muted": "#B5C3D8" if DARK else "#52657E",
    "border": "#31445F" if DARK else "#D9E3F0",
    "primary": "#36BFFA" if DARK else "#087EA4",
    "secondary": "#34D399" if DARK else "#07866F",
    "accent": "#FDBA74" if DARK else "#F07842",
    "purple": "#C4B5FD" if DARK else "#7256C7",
    "danger": "#FB7185" if DARK else "#D94B62",
    "success": "#34D399" if DARK else "#13866C",
    "chart_grid": "#34445A" if DARK else "#E3EAF3",
}


def inject_theme():
    t = THEME

    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&display=swap');

        :root {{
            color-scheme: {"dark" if DARK else "light"};
        }}

        html, body, [class*="css"],
        button, input, textarea {{
            font-family: 'DM Sans', sans-serif !important;
            font-size: 16px;
        }}

        /* Main application */
        html, body,
        .stApp,
        [data-testid="stAppViewContainer"],
        [data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            background: {t['bg']} !important;
            color: {t['text']} !important;
        }}

        [data-testid="stHeader"],
        [data-testid="stToolbar"] {{
            background: {t['bg']} !important;
            color: {t['text']} !important;
        }}

        .block-container {{
            max-width: none !important;
            width: 100% !important;
            padding: 1.1rem 1.5rem 2.5rem 2.5rem !important;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background: {t['sidebar']} !important;
            border-right: 1px solid {t['border']} !important;
            min-width: 350px !important;
            max-width: 350px !important;
            width: 350px !important;
        }}

        [data-testid="stSidebar"] > div:first-child {{
            width: 350px !important;
            background: {t['sidebar']} !important;
        }}

        [data-testid="stSidebarContent"],
        [data-testid="stSidebarUserContent"] {{
            background: {t['sidebar']} !important;
            padding: 1.3rem 1.15rem 2rem 1.15rem !important;
        }}

        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span,
        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] {{
            color: {t['text']} !important;
        }}

        [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {{
            color: {t['muted']} !important;
        }}

        /* General typography */
        h1, h2, h3, h4, h5, h6,
        [data-testid="stMarkdownContainer"] h1,
        [data-testid="stMarkdownContainer"] h2,
        [data-testid="stMarkdownContainer"] h3,
        [data-testid="stMarkdownContainer"] h4 {{
            color: {t['text']} !important;
            font-weight: 800 !important;
        }}

        p, li, label,
        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {{
            color: {t['text']};
        }}

        strong, b {{
            color: {t['text']} !important;
        }}

        [data-testid="stCaptionContainer"] p,
        .stCaption {{
            color: {t['muted']} !important;
            font-size: 0.92rem !important;
        }}

        /* Navigation */
        [data-testid="stSidebar"] [data-testid="stRadio"] label {{
            padding: 7px 10px !important;
            border-radius: 8px !important;
            font-size: 0.98rem !important;
            font-weight: 600 !important;
        }}

        [data-testid="stSidebar"] [data-testid="stRadio"] label:hover {{
            background: {t['surface2']} !important;
        }}

        [data-testid="stRadio"] div[role="radiogroup"] label,
        [data-testid="stCheckbox"] label {{
            color: {t['text']} !important;
        }}

        /* Inputs */
        input, textarea,
        [data-baseweb="input"] input,
        [data-baseweb="textarea"] textarea {{
            background: {t['surface']} !important;
            color: {t['text']} !important;
            -webkit-text-fill-color: {t['text']} !important;
            border-color: {t['border']} !important;
        }}

        input::placeholder,
        textarea::placeholder {{
            color: {t['muted']} !important;
            opacity: 1 !important;
            -webkit-text-fill-color: {t['muted']} !important;
        }}

        [data-testid="stDateInput"] input,
        [data-testid="stTextInput"] input {{
            min-height: 43px !important;
            border-radius: 8px !important;
        }}

        [data-testid="stDateInput"] button,
        [data-testid="stDateInput"] svg {{
            color: {t['text']} !important;
            fill: {t['text']} !important;
        }}

        /* Select and multiselect */
        [data-baseweb="select"] > div,
        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div {{
            background: {t['surface']} !important;
            color: {t['text']} !important;
            border-color: {t['border']} !important;
        }}

        [data-baseweb="select"] *,
        [data-testid="stMultiSelect"] * {{
            color: {t['text']} !important;
        }}

        [data-baseweb="tag"] {{
            background: {t['surface2']} !important;
            border: 1px solid {t['border']} !important;
        }}

        [data-baseweb="tag"] span {{
            color: {t['text']} !important;
        }}

        /* Dropdowns and popovers */
        [data-baseweb="popover"],
        [data-baseweb="menu"],
        [role="listbox"],
        [data-testid="stDateInput"] [data-baseweb="popover"] {{
            background: {t['surface']} !important;
            border: 1px solid {t['border']} !important;
            color: {t['text']} !important;
        }}

        [role="option"],
        [data-baseweb="menu"] li {{
            background: {t['surface']} !important;
            color: {t['text']} !important;
        }}

        [role="option"]:hover,
        [data-baseweb="menu"] li:hover {{
            background: {t['surface2']} !important;
            color: {t['text']} !important;
        }}

        /* Calendar */
        [data-baseweb="calendar"],
        [data-baseweb="calendar"] * {{
            color: {t['text']} !important;
        }}

        [data-baseweb="calendar"] button {{
            background: transparent !important;
            border-color: transparent !important;
        }}

        /* Sliders */
        [data-testid="stSlider"] *,
        [data-testid="stSelectSlider"] * {{
            color: {t['text']} !important;
        }}

        /* Metrics */
        [data-testid="stMetric"] {{
            background: {t['surface']} !important;
            border: 1px solid {t['border']} !important;
            border-top: 4px solid {t['primary']} !important;
            border-radius: 15px !important;
            padding: 16px 18px !important;
            box-shadow: 0 5px 18px rgba(0,0,0,{'0.18' if DARK else '0.045'}) !important;
        }}

        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] * {{
            color: {t['muted']} !important;
        }}

        [data-testid="stMetricValue"],
        [data-testid="stMetricValue"] * {{
            color: {t['text']} !important;
            font-size: 1.8rem !important;
            font-weight: 800 !important;
        }}

        [data-testid="stMetricDelta"] {{
            font-size: 0.9rem !important;
        }}

        /* Tables */
        [data-testid="stDataFrame"],
        [data-testid="stTable"] {{
            background: {t['surface']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 12px !important;
            color: {t['text']} !important;
        }}

        [data-testid="stDataFrame"] *,
        [data-testid="stTable"] * {{
            color: {t['text']} !important;
        }}

        /* Charts */
        [data-testid="stPlotlyChart"] {{
            background: {t['surface']} !important;
            border: 1px solid {t['border']} !important;
            border-radius: 15px !important;
            padding: 8px !important;
        }}

        /* Tabs and expanders */
        [data-testid="stTabs"] button,
        [data-testid="stExpander"] summary,
        [data-testid="stExpander"] summary span {{
            color: {t['text']} !important;
        }}

        [data-testid="stExpander"] {{
            background: {t['surface']} !important;
            border: 1px solid {t['border']} !important;
        }}

        /* Alerts */
        [data-testid="stAlert"] {{
            color: {t['text']} !important;
        }}

        [data-testid="stAlert"] p,
        [data-testid="stAlert"] span {{
            color: {t['text']} !important;
        }}

        /* Standard buttons */
        .stButton:not(.st-key-theme_toggle) button,
        .stDownloadButton button {{
            background: {t['primary']} !important;
            color: #FFFFFF !important;
            border: 1px solid {t['primary']} !important;
            border-radius: 9px !important;
            font-weight: 700 !important;
            padding: 0.45rem 0.9rem !important;
        }}

        .stButton:not(.st-key-theme_toggle) button:hover,
        .stDownloadButton button:hover {{
            filter: brightness(0.92);
        }}

        /* Icon-only theme toggle */
        .st-key-theme_toggle button,
        .st-key-theme_toggle button:hover,
        .st-key-theme_toggle button:focus,
        .st-key-theme_toggle button:active {{
            min-height: 46px !important;
            min-width: 46px !important;
            width: 46px !important;
            height: 46px !important;
            padding: 0 !important;
            margin: 0 !important;
            border: none !important;
            outline: none !important;
            box-shadow: none !important;
            border-radius: 50% !important;
            background: transparent !important;
            color: {t['text']} !important;
            font-size: 1.65rem !important;
            font-weight: 700 !important;
            line-height: 1 !important;
        }}

        .st-key-theme_toggle button p,
        .st-key-theme_toggle button span {{
            color: {t['text']} !important;
            font-size: 1.65rem !important;
        }}

        .st-key-theme_toggle button:hover {{
            opacity: 0.75 !important;
        }}

        /* Portal styling */
        .portal-brand {{
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 2px;
            color: {t['primary']} !important;
            text-transform: uppercase;
        }}

        .portal-title {{
            font-size: 1.55rem;
            font-weight: 800;
            color: {t['text']} !important;
            margin-top: 3px;
            letter-spacing: -0.7px;
        }}

        .portal-subtitle {{
            color: {t['muted']} !important;
            font-size: 0.82rem;
            margin-top: 2px;
        }}

        .page-kicker {{
            color: {t['primary']} !important;
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 1.7px;
            text-transform: uppercase;
        }}

        .page-subtitle {{
            color: {t['muted']} !important;
            font-size: 1rem;
        }}

        .notice {{
            background: {t['surface2']};
            border: 1px solid {t['border']};
            border-left: 5px solid {t['primary']};
            padding: 15px 18px;
            border-radius: 11px;
            color: {t['text']} !important;
            margin: 10px 0 18px 0;
        }}

        .notice-warn {{
            background: {'#3B2930' if DARK else '#FFF1E9'};
            border: 1px solid {'#75404C' if DARK else '#F7D4C5'};
            border-left: 5px solid {t['accent']};
            padding: 15px 18px;
            border-radius: 11px;
            color: {t['text']} !important;
            margin: 10px 0 18px 0;
        }}

        .notice *,
        .notice-warn * {{
            color: {t['text']} !important;
        }}

        .nav-caption {{
            color: {t['muted']} !important;
            font-size: 0.72rem;
            font-weight: 800;
            letter-spacing: 1.4px;
            margin: 12px 0 4px 5px;
        }}

        hr {{
            border-color: {t['border']} !important;
        }}

        /* Visible keyboard focus for other controls */
        .stButton:not(.st-key-theme_toggle) button:focus-visible,
        .stDownloadButton button:focus-visible,
        input:focus-visible,
        textarea:focus-visible {{
            outline: 2px solid {t['primary']} !important;
            outline-offset: 2px !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_theme()

# ============================================================
# DATA
# ============================================================

@st.cache_data
def load_data():
    names = {
        "orders": "orders_clean.csv",
        "refunds": "refunds_clean.csv",
        "experiment": "experiment_group_results.csv",
        "experiment_weekly": "experiment_weekly_results.csv",
        "city_hour": "city_hour_economics.csv",
    }

    loaded = {}

    for key, filename in names.items():
        path = DATA / filename

        if not path.exists():
            raise FileNotFoundError(
                f"Required data file missing: {path}"
            )

        loaded[key] = pd.read_csv(path)

    orders = loaded["orders"]
    refunds = loaded["refunds"]

    orders["order_date"] = pd.to_datetime(
        orders["order_date"], errors="coerce"
    )
    orders["order_hour"] = pd.to_numeric(
        orders["order_hour"], errors="coerce"
    )

    for c in ["gmv", "net_revenue", "rider_cost", "packaging_cost"]:
        orders[c] = pd.to_numeric(orders[c], errors="coerce")

    refunds["order_date"] = pd.to_datetime(
        refunds["order_date"], errors="coerce"
    )

    for c in ["gmv", "refund_net_revenue"]:
        refunds[c] = pd.to_numeric(refunds[c], errors="coerce")

    if "week_start" in loaded["experiment_weekly"]:
        loaded["experiment_weekly"]["week_start"] = pd.to_datetime(
            loaded["experiment_weekly"]["week_start"],
            errors="coerce",
        )

    return loaded


try:
    data = load_data()
except Exception as exc:
    st.error(f"Data loading failed: {exc}")
    st.stop()

orders_all = data["orders"].copy()
refunds_all = data["refunds"].copy()

# ============================================================
# HELPERS
# ============================================================

def money(v):
    return f"₹{v:,.2f}"


def div(a, b):
    return a / b if b else 0.0


def chart(fig, height=360):
    fig.update_layout(
        height=height,
        paper_bgcolor=THEME["surface"],
        plot_bgcolor=THEME["surface"],
        font=dict(
            color=THEME["text"],
            family="DM Sans",
            size=13,
        ),
        title=dict(
            font=dict(color=THEME["text"], size=17),
        ),
        margin=dict(l=25, r=25, t=55, b=25),
        legend=dict(
            font=dict(color=THEME["text"], size=12),
            bgcolor="rgba(0,0,0,0)",
        ),
        xaxis=dict(
            gridcolor=THEME["chart_grid"],
            zerolinecolor=THEME["border"],
            color=THEME["text"],
            tickfont=dict(color=THEME["text"]),
            title_font=dict(color=THEME["text"]),
        ),
        yaxis=dict(
            gridcolor=THEME["chart_grid"],
            zerolinecolor=THEME["border"],
            color=THEME["text"],
            tickfont=dict(color=THEME["text"]),
            title_font=dict(color=THEME["text"]),
        ),
        hoverlabel=dict(
            bgcolor=THEME["surface2"],
            font=dict(color=THEME["text"], size=13),
            bordercolor=THEME["border"],
        ),
    )
    return fig


def header(kicker, title, subtitle):
    st.markdown(
        f'<div class="page-kicker">{kicker}</div>'
        f'<h1 style="margin:4px 0 0 0">{title}</h1>'
        f'<p class="page-subtitle">{subtitle}</p>',
        unsafe_allow_html=True,
    )


def metric_row(items):
    cols = st.columns(len(items))

    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def filtered_orders(cities, start, end):
    frame = orders_all[
        orders_all["city"].isin(cities)
        & orders_all["order_date"].between(
            pd.Timestamp(start), pd.Timestamp(end)
        )
    ].copy()

    # Refunds must follow their ORIGINAL delivered orders.
    # Never classify refunds using their transaction date.

    selected_order_ids = set(frame["order_id"].dropna())

    refund_period = refunds_all[
        refunds_all["base_order_id"].isin(selected_order_ids)
    ].copy()

    refund_summary = (
        refund_period.groupby("base_order_id")
        .agg(
            refund_gmv=("gmv", "sum"),
            refund_net_revenue=("refund_net_revenue", "sum"),
        )
        .reset_index()
        .rename(columns={"base_order_id": "order_id"})
    )

    frame = frame.merge(
        refund_summary,
        on="order_id",
        how="left",
        validate="one_to_one",
    )

    frame[["refund_gmv", "refund_net_revenue"]] = frame[
        ["refund_gmv", "refund_net_revenue"]
    ].fillna(0)

    frame["revenue_after_refunds"] = (
        frame["net_revenue"] + frame["refund_net_revenue"]
    )

    frame["variable_contribution"] = (
        frame["revenue_after_refunds"]
        - frame["rider_cost"]
        - frame["packaging_cost"]
    )

    return frame


def fixed_cost(
    cities,
    start,
    end,
    cost_per_store=DEFAULT_FIXED_COST,
):
    effective_start = max(pd.Timestamp(start), LAUNCH_DATE)

    effective_end = min(
        pd.Timestamp(end),
        orders_all["order_date"].max().normalize(),
    )

    if effective_start > effective_end:
        return 0.0, 0

    nights = (
        effective_end.normalize() - effective_start.normalize()
    ).days + 1

    return (
        len(cities)
        * NIGHT_STORES_PER_CITY
        * cost_per_store
        * nights,
        nights,
    )


def download_csv(frame, filename, label="Download CSV"):
    st.download_button(
        label,
        frame.to_csv(index=False).encode("utf-8"),
        file_name=filename,
        mime="text/csv",
    )


# ============================================================
# SIDEBAR NAVIGATION
# ============================================================

with st.sidebar:
    st.markdown(
        '<div class="portal-brand">Operations intelligence</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="portal-title">🌙 NIGHT OWL</div>',
        unsafe_allow_html=True,
    )

    st.markdown(
        '<div class="portal-subtitle">ZIPTTO · DECISION PORTAL</div>',
        unsafe_allow_html=True,
    )

    st.divider()

    st.markdown(
        '<div class="nav-caption">WORKSPACE</div>',
        unsafe_allow_html=True,
    )

    main_page = st.radio(
        "Main navigation",
        [
            "Dashboard",
            "Night Economics",
            "Profit Simulator",
            "Experiment Lab",
            "Customer Intelligence",
            "Demand Forecast",
        ],
        label_visibility="collapsed",
        key="main_navigation",
    )

    st.markdown(
        '<div class="nav-caption">DATA & REPORTS</div>',
        unsafe_allow_html=True,
    )

    utility = st.radio(
        "Data tools",
        [
            "— Select a tool —",
            "Data Quality",
            "Data Explorer",
            "About this project",
        ],
        label_visibility="collapsed",
        key="utility_navigation",
    )

    page = main_page if utility == "— Select a tool —" else utility

    st.divider()

    st.markdown(
        '<div class="nav-caption">GLOBAL FILTERS</div>',
        unsafe_allow_html=True,
    )

    cities_available = sorted(
        orders_all["city"].dropna().unique()
    )

    cities = st.multiselect(
        "Operating cities",
        cities_available,
        default=cities_available,
    )

    min_date = max(
        LAUNCH_DATE,
        orders_all["order_date"].min(),
    ).date()

    max_date = orders_all["order_date"].max().date()

    date_range = st.date_input(
        "Analysis period",
        value=(min_date, max_date),
        min_value=orders_all["order_date"].min().date(),
        max_value=max_date,
    )

    st.caption("Night operations: 00:00–04:00 IST")
    st.caption("Launch date: 28 September 2026")


# ============================================================
# FILTER VALIDATION
# ============================================================

if not cities:
    st.warning("Choose at least one operating city from the sidebar.")
    st.stop()

if not isinstance(date_range, (tuple, list)) or len(date_range) != 2:
    st.warning("Select both the start and end dates.")
    st.stop()

start_date, end_date = date_range

if start_date > end_date:
    st.error("Start date cannot be after end date.")
    st.stop()

df = filtered_orders(cities, start_date, end_date)

if df.empty and page not in ["Data Quality", "About this project"]:
    st.warning("No orders match the selected filters.")
    st.stop()

night = df[
    df["day_type"].astype(str).str.lower() == "night"
].copy()

day = df[
    df["day_type"].astype(str).str.lower() == "day"
].copy()

fixed, nights_count = fixed_cost(
    cities,
    start_date,
    end_date,
)

orders_count = df["order_id"].nunique()
night_count = night["order_id"].nunique()

night_share = div(night_count, orders_count) * 100

night_variable = night["variable_contribution"].sum()
day_variable = day["variable_contribution"].sum()

night_total = night_variable - fixed

night_per_order = div(night_total, night_count)

day_per_order = div(
    day_variable,
    day["order_id"].nunique(),
)


# ============================================================
# PORTAL HEADER + THEME SWITCH
# ============================================================

top_left, theme_col, session_col = st.columns([8, 0.65, 1.2])

with top_left:
    st.markdown("### ZIPTTO · NIGHT OPERATIONS")

    st.caption(
        f"Workspace / {page}  ·  "
        f"{start_date:%d %b %Y} – {end_date:%d %b %Y}"
    )

with theme_col:
    st.markdown(
        "<div style='height:5px'></div>",
        unsafe_allow_html=True,
    )

    theme_icon = "☀️" if DARK else "🌙"

    if st.button(
        theme_icon,
        key="theme_toggle",
        help="Switch to light mode" if DARK else "Switch to dark mode",
        use_container_width=True,
    ):
        st.session_state.appearance = (
            "Light" if DARK else "Dark"
        )
        st.rerun()

with session_col:
    st.markdown(
        f'<div style="text-align:right;'
        f'color:{THEME["muted"]};padding-top:12px">'
        f'<b>{appearance} mode</b><br>Session 2026</div>',
        unsafe_allow_html=True,
    )

st.divider()


# ============================================================
# 01. DASHBOARD
# ============================================================

if page == "Dashboard":

    header(
        "01 / COMMAND CENTER",
        "Dashboard",
        "Your late-night delivery business at a glance.",
    )

    metric_row([
        (
            "Delivered orders",
            f"{orders_count:,}",
            "Clean delivered orders in selected period",
        ),
        (
            "Gross GMV",
            money(df["gmv"].sum()),
            "Before refunds",
        ),
        (
            "Night order share",
            f"{night_share:.2f}%",
            "Share of selected delivered orders",
        ),
        (
            "Night contribution / order",
            money(night_per_order),
            "After allocated fixed night-store cost",
        ),
    ])

    a, b = st.columns([1.55, 1])

    with a:
        st.markdown("#### Weekly order activity")

        weekly = df.copy()

        weekly["week_start"] = (
            weekly["order_date"]
            .dt.to_period("W")
            .apply(lambda p: p.start_time)
        )

        weekly = (
            weekly.groupby(["week_start", "day_type"])
            .agg(orders=("order_id", "nunique"))
            .reset_index()
        )

        fig = px.bar(
            weekly,
            x="week_start",
            y="orders",
            color="day_type",
            barmode="group",
            color_discrete_map={
                "Night": THEME["accent"],
                "Day": THEME["primary"],
            },
            title="Day vs night demand",
        )

        st.plotly_chart(
            chart(fig, 390),
            use_container_width=True,
        )

    with b:
        st.markdown("#### Contribution snapshot")

        contribution = pd.DataFrame({
            "Period": ["Night", "Day"],
            "Contribution": [night_total, day_variable],
        })

        fig = px.bar(
            contribution,
            x="Period",
            y="Contribution",
            color="Period",
            color_discrete_map={
                "Night": THEME["accent"],
                "Day": THEME["secondary"],
            },
            text_auto=".2s",
            title="Total contribution (₹)",
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=THEME["muted"],
        )

        st.plotly_chart(
            chart(fig, 390),
            use_container_width=True,
        )

    st.markdown("#### Key business indicators")

    night_customers = night.groupby("customer_id")["order_id"].nunique()

    repeat = div(
        (night_customers >= 2).sum(),
        len(night_customers),
    ) * 100

    ontime = df["is_on_time"].astype(bool).mean() * 100

    refund_rate = div(
        abs(df["refund_gmv"].sum()),
        df["gmv"].sum(),
    ) * 100

    metric_row([
        (
            "Night repeat rate",
            f"{repeat:.2f}%",
            "Night customers with 2+ night orders",
        ),
        (
            "On-time delivery",
            f"{ontime:.2f}%",
            "All selected delivered orders",
        ),
        (
            "Refund GMV rate",
            f"{refund_rate:.2f}%",
            "Refunded GMV / delivered GMV",
        ),
    ])

    if night_per_order < 0:
        st.markdown(
            '<div class="notice-warn"><b>Decision signal:</b> '
            'Night operations are below fully allocated break-even '
            'in the selected period. Improve unit economics before '
            'expanding coverage.</div>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="notice"><b>Positive signal:</b> '
            'Night operations are contribution-positive after '
            'allocated fixed costs.</div>',
            unsafe_allow_html=True,
        )


# ============================================================
# 02. NIGHT ECONOMICS
# ============================================================

elif page == "Night Economics":

    header(
        "02 / FINANCE & OPERATIONS",
        "Night Economics",
        "Explore profitability by city and hour.",
    )

    metric_row([
        ("Night orders", f"{night_count:,}", "Selected period"),
        (
            "Variable contribution",
            money(night_variable),
            "Before fixed store costs",
        ),
        (
            "Fixed store cost",
            money(fixed),
            f"{nights_count} calendar nights",
        ),
        (
            "Final contribution",
            money(night_total),
            "After fixed store costs",
        ),
    ])

    city = (
        night.groupby("city")
        .agg(
            orders=("order_id", "nunique"),
            variable_contribution=("variable_contribution", "sum"),
        )
        .reset_index()
    )

    city["fixed_cost"] = (
        NIGHT_STORES_PER_CITY
        * DEFAULT_FIXED_COST
        * nights_count
    )

    city["total_contribution"] = (
        city["variable_contribution"] - city["fixed_cost"]
    )

    city["contribution_per_order"] = (
        city["total_contribution"]
        / city["orders"].replace(0, np.nan)
    )

    c1, c2 = st.columns(2)

    with c1:
        fig = px.bar(
            city.sort_values("contribution_per_order"),
            x="contribution_per_order",
            y="city",
            orientation="h",
            color="contribution_per_order",
            color_continuous_scale=[
                "#E65C70",
                "#F5BD61",
                "#24A987",
            ],
            title="Contribution per night order (₹)",
        )

        fig.add_vline(
            x=0,
            line_dash="dash",
            line_color=THEME["muted"],
        )

        st.plotly_chart(
            chart(fig, 400),
            use_container_width=True,
        )

    with c2:
        hourly = (
            night.groupby(["city", "order_hour"])
            .agg(
                orders=("order_id", "nunique"),
                contribution=("variable_contribution", "sum"),
            )
            .reset_index()
        )

        hourly["contribution_per_order"] = (
            hourly["contribution"]
            / hourly["orders"].replace(0, np.nan)
        )

        fig = px.density_heatmap(
            hourly,
            x="order_hour",
            y="city",
            z="contribution_per_order",
            histfunc="avg",
            color_continuous_scale="Viridis",
            title="City × hour variable contribution / order",
            labels={
                "order_hour": "Hour (IST)",
                "contribution_per_order": "₹ / order",
            },
        )

        st.plotly_chart(
            chart(fig, 400),
            use_container_width=True,
        )

    st.dataframe(
        city.round(2),
        use_container_width=True,
        hide_index=True,
    )

    download_csv(
        city,
        "zippto_city_night_economics.csv",
    )


# ============================================================
# 03. PROFIT SIMULATOR
# ============================================================

elif page == "Profit Simulator":

    header(
        "03 / SCENARIO PLANNING",
        "Profit Simulator",
        "Test operational changes against the selected night cohort.",
    )

    st.markdown(
        '<div class="notice">Sensitivity model: this applies scenario '
        'changes to historical night orders. It is not a causal '
        'demand forecast.</div>',
        unsafe_allow_html=True,
    )

    l, r = st.columns([1, 1.35])

    with l:
        st.markdown("#### Scenario controls")

        fee_change = st.slider(
            "Additional delivery fee per night order (₹)",
            -30.0, 60.0, 0.0, 1.0,
        )

        rider_change = st.slider(
            "Rider cost change per order (₹)",
            -30.0, 50.0, 0.0, 1.0,
        )

        packaging_change = st.slider(
            "Packaging cost change per order (₹)",
            -10.0, 20.0, 0.0, 1.0,
        )

        volume_change = st.slider(
            "Night order volume change (%)",
            -50, 100, 0, 5,
        )

        store_cost = st.slider(
            "Store cost per store-night (₹)",
            1000, 5000, 2300, 100,
        )

    baseline_orders = len(night)

    projected_orders = int(
        round(baseline_orders * (1 + volume_change / 100))
    )

    unit = div(night_variable, baseline_orders)

    scenario_variable = (
        unit * projected_orders
        + (
            fee_change
            - rider_change
            - packaging_change
        ) * projected_orders
    )

    scenario_fixed = (
        len(cities)
        * NIGHT_STORES_PER_CITY
        * store_cost
        * nights_count
    )

    scenario_total = scenario_variable - scenario_fixed

    scenario_per_order = div(
        scenario_total,
        projected_orders,
    )

    required = (
        int(np.ceil(
            scenario_fixed
            / (
                unit
                + fee_change
                - rider_change
                - packaging_change
            )
        ))
        if (
            unit
            + fee_change
            - rider_change
            - packaging_change
        ) > 0
        else 0
    )

    with r:
        st.markdown("#### Scenario results")

        metric_row([
            (
                "Projected orders",
                f"{projected_orders:,}",
                "Volume-adjusted",
            ),
            (
                "Contribution / order",
                money(scenario_per_order),
                "After fixed cost allocation",
            ),
        ])

        st.metric(
            "Projected total contribution",
            money(scenario_total),
            delta=money(scenario_total - night_total),
        )

        st.metric(
            "Estimated break-even orders",
            f"{required:,}" if required else "Not achievable",
        )

        compare = pd.DataFrame({
            "Scenario": ["Current baseline", "What-if"],
            "Contribution": [night_total, scenario_total],
        })

        fig = px.bar(
            compare,
            x="Scenario",
            y="Contribution",
            color="Scenario",
            color_discrete_map={
                "Current baseline": THEME["purple"],
                "What-if": THEME["secondary"],
            },
            text_auto=".2s",
            title="Baseline vs scenario",
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=THEME["muted"],
        )

        st.plotly_chart(
            chart(fig, 330),
            use_container_width=True,
        )

        if scenario_total >= 0:
            st.success(
                "This scenario is contribution-positive after fixed costs."
            )
        else:
            st.warning(
                "This scenario remains contribution-negative."
            )

    st.caption(
        "Assumption: projected orders retain the historical average "
        "variable contribution. Fee, rider and packaging changes are "
        "applied per projected order."
    )


# ============================================================
# 04. EXPERIMENT LAB
# ============================================================

elif page == "Experiment Lab":

    header(
        "04 / EXPERIMENTATION",
        "Experiment Lab",
        "Understand whether free delivery created profitable growth.",
    )

    exp = data["experiment"].copy()

    needed = {
        "experiment_group",
        "average_night_orders_per_user",
        "average_contribution_per_user",
    }

    if not needed.issubset(exp.columns):
        st.error(
            f"Experiment result file is missing columns: "
            f"{sorted(needed - set(exp.columns))}"
        )
        st.stop()

    st.dataframe(
        exp.round(3),
        use_container_width=True,
        hide_index=True,
    )

    l, r = st.columns(2)

    with l:
        fig = px.bar(
            exp,
            x="experiment_group",
            y="average_night_orders_per_user",
            color="experiment_group",
            color_discrete_sequence=[
                THEME["primary"],
                THEME["secondary"],
            ],
            text_auto=".3f",
            title="Night orders per assigned user",
        )

        st.plotly_chart(
            chart(fig, 350),
            use_container_width=True,
        )

    with r:
        fig = px.bar(
            exp,
            x="experiment_group",
            y="average_contribution_per_user",
            color="experiment_group",
            color_discrete_sequence=[
                THEME["purple"],
                THEME["accent"],
            ],
            text_auto=".2f",
            title="Contribution per assigned user (₹)",
        )

        st.plotly_chart(
            chart(fig, 350),
            use_container_width=True,
        )

    weekly = data["experiment_weekly"].copy()

    if {"week_start", "treatment_lift_pct"}.issubset(weekly.columns):

        weekly = (
            weekly.dropna(subset=["week_start"])
            .sort_values("week_start")
        )

        fig = px.line(
            weekly,
            x="week_start",
            y="treatment_lift_pct",
            markers=True,
            title="Weekly free-delivery frequency lift (%)",
            color_discrete_sequence=[THEME["primary"]],
        )

        fig.add_hline(
            y=0,
            line_dash="dash",
            line_color=THEME["muted"],
        )

        st.plotly_chart(
            chart(fig, 350),
            use_container_width=True,
        )

    st.markdown(
        '<div class="notice-warn"><b>Interpretation:</b> '
        'Free delivery increased night order frequency by 14.86%, '
        'but conversion lift was not statistically significant. '
        'Contribution per assigned user fell from ₹38.44 to ₹25.71. '
        'Higher order frequency did not translate into better '
        'economics.</div>',
        unsafe_allow_html=True,
    )

    st.caption(
        "Frequency and contribution inference use customer-level "
        "assignment. AOV is descriptive because repeated orders from "
        "a customer are not independent."
    )


# ============================================================
# 05. CUSTOMER INTELLIGENCE
# ============================================================

elif page == "Customer Intelligence":

    header(
        "05 / CUSTOMER BEHAVIOUR",
        "Customer Intelligence",
        "Segment customers by day and night ordering behaviour.",
    )

    customer = (
        df.groupby("customer_id")
        .agg(
            day_orders=(
                "day_type",
                lambda s: (
                    s.astype(str).str.lower() == "day"
                ).sum(),
            ),
            night_orders=(
                "day_type",
                lambda s: (
                    s.astype(str).str.lower() == "night"
                ).sum(),
            ),
            total_orders=("order_id", "nunique"),
        )
        .reset_index()
    )

    customer["segment"] = np.select(
        [
            (
                (customer["day_orders"] > 0)
                & (customer["night_orders"] > 0)
            ),
            customer["night_orders"] > 0,
            customer["day_orders"] > 0,
        ],
        [
            "Day + Night",
            "Night only",
            "Day only",
        ],
        default="Unclassified",
    )

    segments = (
        customer.groupby("segment")
        .agg(
            customers=("customer_id", "nunique"),
            orders=("total_orders", "sum"),
        )
        .reset_index()
    )

    night_cust = customer[
        customer["night_orders"] > 0
    ]

    repeat = div(
        (night_cust["night_orders"] >= 2).sum(),
        len(night_cust),
    ) * 100

    metric_row([
        (
            "Active customers",
            f"{len(customer):,}",
            "Selected cohort",
        ),
        (
            "Night customers",
            f"{len(night_cust):,}",
            "At least one night order",
        ),
        (
            "Night repeat rate",
            f"{repeat:.2f}%",
            "Two or more night orders",
        ),
    ])

    l, r = st.columns(2)

    with l:
        fig = px.pie(
            segments,
            names="segment",
            values="customers",
            hole=0.58,
            color="segment",
            color_discrete_map={
                "Day + Night": THEME["secondary"],
                "Night only": THEME["accent"],
                "Day only": THEME["primary"],
            },
            title="Customer mix",
        )

        st.plotly_chart(
            chart(fig, 370),
            use_container_width=True,
        )

    with r:
        fig = px.bar(
            segments,
            x="segment",
            y="customers",
            color="segment",
            color_discrete_map={
                "Day + Night": THEME["secondary"],
                "Night only": THEME["accent"],
                "Day only": THEME["primary"],
            },
            text_auto=".3s",
            title="Customers by segment",
        )

        st.plotly_chart(
            chart(fig, 370),
            use_container_width=True,
        )

    st.dataframe(
        segments,
        use_container_width=True,
        hide_index=True,
    )

    download_csv(
        segments,
        "zippto_customer_segments.csv",
    )


# ============================================================
# 06. DEMAND FORECAST
# ============================================================

elif page == "Demand Forecast":

    header(
        "06 / PLANNING",
        "Four-week demand outlook",
        "A transparent baseline using the most recent four weeks.",
    )

    history = orders_all[
        orders_all["city"].isin(cities)
        & (
            orders_all["day_type"].astype(str).str.lower()
            == "night"
        )
        & (orders_all["order_date"] >= LAUNCH_DATE)
        & (
            orders_all["order_date"]
            <= pd.Timestamp(end_date)
        )
    ].copy()

    history["week_start"] = (
        history["order_date"]
        .dt.to_period("W")
        .apply(lambda p: p.start_time)
    )

    weekly = (
        history.groupby("week_start")
        .agg(night_orders=("order_id", "nunique"))
        .reset_index()
        .sort_values("week_start")
    )

    if len(weekly) < 4:
        st.warning(
            "At least four historical weeks are needed for this baseline."
        )
        st.stop()

    baseline = weekly["night_orders"].tail(4).mean()

    variability = weekly["night_orders"].tail(4).std(ddof=1)

    variability = (
        0.0 if pd.isna(variability) else variability
    )

    last = weekly["week_start"].max()

    forecast = pd.DataFrame({
        "week_start": [
            last + pd.Timedelta(weeks=i)
            for i in range(1, 5)
        ],
        "forecast_orders": [baseline] * 4,
    })

    forecast["lower_estimate"] = (
        baseline - 1.96 * variability
    ).clip(min=0)

    forecast["upper_estimate"] = (
        baseline + 1.96 * variability
    )

    metric_row([
        (
            "Recent weekly average",
            f"{baseline:,.0f}",
            "Last four observed weeks",
        ),
        (
            "Four-week projected orders",
            f"{baseline * 4:,.0f}",
            "Baseline total",
        ),
        (
            "Observed weeks",
            f"{len(weekly):,}",
            "Since launch",
        ),
    ])

    hist = weekly.rename(
        columns={"night_orders": "orders"}
    ).copy()

    hist["series"] = "Observed"

    future = forecast.rename(
        columns={"forecast_orders": "orders"}
    )[["week_start", "orders"]].copy()

    future["series"] = "Baseline forecast"

    combined = pd.concat(
        [
            hist[["week_start", "orders", "series"]],
            future,
        ],
        ignore_index=True,
    )

    fig = px.line(
        combined,
        x="week_start",
        y="orders",
        color="series",
        markers=True,
        color_discrete_map={
            "Observed": THEME["primary"],
            "Baseline forecast": THEME["accent"],
        },
        title="Observed and forecast night orders",
    )

    fig.add_trace(
        go.Scatter(
            x=(
                list(forecast["week_start"])
                + list(forecast["week_start"][::-1])
            ),
            y=(
                list(forecast["upper_estimate"])
                + list(forecast["lower_estimate"][::-1])
            ),
            fill="toself",
            fillcolor="rgba(240,120,66,0.15)",
            line=dict(color="rgba(0,0,0,0)"),
            name="Recent variability band",
            hoverinfo="skip",
        )
    )

    st.plotly_chart(
        chart(fig, 420),
        use_container_width=True,
    )

    st.dataframe(
        forecast.round(0),
        use_container_width=True,
        hide_index=True,
    )

    download_csv(
        forecast,
        "zippto_four_week_forecast.csv",
    )

    st.warning(
        "Baseline forecast only; the shaded band represents recent "
        "weekly variability, not a formal prediction interval."
    )


# ============================================================
# 07. DATA QUALITY
# ============================================================

elif page == "Data Quality":

    header(
        "07 / DATA GOVERNANCE",
        "Data Quality",
        "Review the cleaning controls behind the analysis.",
    )

    metric_row([
        ("Raw order rows", "340,249", "Original source file"),
        (
            "Clean delivered rows",
            f"{len(orders_all):,}",
            "Validated dataset",
        ),
        (
            "Clean refund rows",
            f"{len(refunds_all):,}",
            "Unique linked refunds",
        ),
        (
            "Duplicate rows removed",
            "3,702",
            "Extra duplicate order rows",
        ),
    ])

    audit = pd.DataFrame({
        "Audit item": [
            "Duplicate order rows",
            "UTC timestamps normalised",
            "City spellings corrected",
            "Test rows removed after deduplication",
            "Cancelled rows excluded after deduplication",
            "Unmatched refund links",
            "Missing delivery durations",
        ],
        "Result": [
            "3,702 removed",
            "102,224 rows",
            "57,029 rows",
            "900 rows",
            "8,661 rows",
            "0",
            "0",
        ],
        "Status": ["PASS"] * 7,
    })

    st.dataframe(
        audit,
        use_container_width=True,
        hide_index=True,
    )

    is_test = (
        orders_all["is_test"]
        .astype(str)
        .str.lower()
        .isin(["true", "1", "yes"])
        .any()
    )

    checks = [
        (
            "Unique delivered order IDs",
            orders_all["order_id"].is_unique,
        ),
        (
            "Unique refund IDs",
            refunds_all["order_id"].is_unique,
        ),
        (
            "No test orders",
            not is_test,
        ),
        (
            "Canonical city names",
            set(orders_all["city"].dropna().unique())
            == {
                "Bengaluru",
                "Mumbai",
                "Gurugram",
                "Hyderabad",
            },
        ),
        (
            "Night hours limited to 00:00–03:59",
            orders_all.loc[
                orders_all["day_type"].astype(str).str.lower()
                == "night",
                "order_hour",
            ].between(0, 3).all(),
        ),
    ]

    for label, passed in checks:
        if passed:
            st.success(f"PASS · {label}")
        else:
            st.error(f"FAIL · {label}")

    download_csv(
        audit,
        "zippto_data_quality_audit.csv",
    )


# ============================================================
# 08. DATA EXPLORER
# ============================================================

elif page == "Data Explorer":

    header(
        "08 / DATA TOOLS",
        "Data Explorer",
        "Inspect the filtered clean-order records.",
    )

    st.caption(
        "The table respects your selected cities and date range."
    )

    cols = [
        c for c in [
            "order_id",
            "customer_id",
            "city",
            "created_at_ist",
            "order_hour",
            "day_type",
            "gmv",
            "discount",
            "delivery_fee",
            "delivered_minutes",
            "is_on_time",
            "net_revenue",
            "rider_cost",
            "packaging_cost",
            "refund_gmv",
            "refund_net_revenue",
            "variable_contribution",
        ]
        if c in df.columns
    ]

    search = st.text_input(
        "Search order ID or customer ID"
    )

    view = df[cols].copy()

    if search.strip():
        mask = (
            view.astype(str)
            .apply(
                lambda col: col.str.contains(
                    search.strip(),
                    case=False,
                    na=False,
                )
            )
            .any(axis=1)
        )

        view = view[mask]

    st.dataframe(
        view,
        use_container_width=True,
        hide_index=True,
        height=520,
    )

    st.caption(f"Showing {len(view):,} rows.")

    download_csv(
        view,
        "zippto_filtered_order_explorer.csv",
        "Download filtered records",
    )


# ============================================================
# 09. ABOUT THIS PROJECT
# ============================================================

elif page == "About this project":

    header(
        "09 / PROJECT INFORMATION",
        "About Zippto Night Owl",
        "A data-driven decision system for late-night delivery operations.",
    )

    st.markdown(
        """
        <div class="notice">
        <b>Project objective</b><br>
        Evaluate whether late-night delivery is operationally and financially
        sustainable across Bengaluru, Gurugram, Hyderabad and Mumbai.
        </div>
        """,
        unsafe_allow_html=True,
    )

    metric_row([
        (
            "Clean delivered orders",
            "316,981",
            "After deduplication and quality checks",
        ),
        (
            "Cities",
            "4",
            "Four operating markets",
        ),
        (
            "Night repeat rate",
            "85.72%",
            "Customers with 2+ night orders",
        ),
        (
            "Night contribution / order",
            "−₹24.36",
            "Fully allocated historical result",
        ),
    ])

    st.markdown("#### Analytical capabilities")

    st.markdown(
        "- Data quality auditing and timestamp normalisation\n"
        "- City-level GMV, demand and service-quality analysis\n"
        "- Fully allocated contribution-margin analysis\n"
        "- Customer-level free-delivery experiment evaluation\n"
        "- Customer segmentation and four-week baseline forecast\n"
        "- Interactive what-if scenario simulator"
    )

    st.markdown("#### Technology")

    st.markdown(
        "Python · Pandas · NumPy · Plotly · Streamlit · SciPy · SQL"
    )

    st.caption(
        "Forecast and scenario tools are decision-support baselines, "
        "not guarantees or causal predictions."
    )


# ============================================================
# FOOTER
# ============================================================

st.divider()

f1, f2 = st.columns([3, 1])

with f1:
    st.caption(
        "ZIPTTO NIGHT OWL · OPERATIONS INTELLIGENCE PORTAL"
    )

with f2:
    st.caption(
        f"{appearance} appearance · Python / Streamlit"
    )
