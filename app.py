"""Application shell and navigation."""
import streamlit as st

import database
from views import budget, dashboard, expenses, reports

st.set_page_config(
    page_title="Ledger",
    page_icon=":material/account_balance:",
    layout="wide",
)
database.create_tables()

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700&display=swap');

:root {
    --navy: #17283b;
    --text: #202a35;
    --muted: #687386;
    --line: #e7eaf0;
    --surface: #ffffff;
    --canvas: #f5f7fa;
    --green: #2f7d67;
    --green-soft: #edf6f2;
}

html, body, [class*="css"] {
    font-family: "DM Sans", sans-serif;
    color: var(--text);
}
.stApp { background: var(--canvas); }
.block-container {
    max-width: 1180px;
    padding-top: 2.25rem;
    padding-bottom: 3rem;
}
header[data-testid="stHeader"] {
    background: transparent;
}
header[data-testid="stHeader"] [data-testid="stToolbar"] { right: 1rem; }
#MainMenu, footer { visibility: hidden; }

[data-testid="stSidebar"] {
    background: #fff;
    border-right: 1px solid var(--line);
}
[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.25rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] {
    margin-top: 0.75rem;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
    height: 44px;
    margin: 3px 8px;
    border-radius: 8px;
    color: var(--muted);
    font-weight: 600;
}
[data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
    background: var(--green-soft);
    color: var(--green);
}

.brand {
    display: flex;
    align-items: center;
    gap: 10px;
    padding: 0.35rem 0.8rem 1.15rem;
    border-bottom: 1px solid var(--line);
}
.brand-mark {
    width: 36px;
    height: 36px;
    display: grid;
    place-items: center;
    border-radius: 9px;
    background: var(--navy);
    color: #fff;
    font-family: "Manrope", sans-serif;
    font-weight: 700;
}
.brand-name {
    color: var(--navy);
    font-family: "Manrope", sans-serif;
    font-size: 17px;
    font-weight: 700;
    letter-spacing: -0.02em;
}

h1, h2, h3 {
    color: var(--navy);
    font-family: "Manrope", sans-serif;
    letter-spacing: -0.03em;
}
h1 { font-size: 30px !important; margin-bottom: 0.35rem !important; }
h2 { font-size: 20px !important; }
h3 { font-size: 16px !important; }
.eyebrow {
    color: var(--green);
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 0.11em;
    text-transform: uppercase;
    margin-bottom: 4px;
}
.page-subtitle {
    color: var(--muted);
    margin-top: -0.25rem;
    margin-bottom: 1.5rem;
}

[data-testid="stMetric"] {
    background: var(--surface);
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 18px 20px;
    box-shadow: 0 1px 2px rgba(23, 40, 59, 0.03);
}
[data-testid="stMetricLabel"] {
    color: var(--muted);
    font-size: 13px;
}
[data-testid="stMetricValue"] {
    color: var(--navy);
    font-family: "Manrope", sans-serif;
    font-size: 26px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    border-radius: 12px;
    border: 1px solid var(--line);
    background: var(--surface);
}
[data-testid="stDataFrame"] {
    border: 1px solid var(--line);
    border-radius: 10px;
    overflow: hidden;
}
[data-testid="stDataFrameResizable"] { border: none; }

.stButton > button, .stDownloadButton > button {
    border-radius: 8px;
    border: 1px solid #dfe4ea;
    height: 42px;
    font-weight: 700;
}
.stButton > button[kind="primary"], .stDownloadButton > button {
    background: var(--navy);
    color: #fff;
    border: 1px solid var(--navy);
}
.stButton > button[kind="primary"]:hover, .stDownloadButton > button:hover {
    background: #22384f;
    color: #fff;
    border-color: #22384f;
}

div[data-testid="stForm"] {
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px;
    background: #fff;
}
div[data-baseweb="select"] > div,
div[data-testid="stTextInput"] input,
div[data-testid="stNumberInput"] input,
div[data-testid="stDateInput"] input {
    border-radius: 8px;
}
.stTabs [data-baseweb="tab-list"] {
    gap: 24px;
    border-bottom: 1px solid var(--line);
}
.stTabs [data-baseweb="tab"] {
    height: 44px;
    font-weight: 700;
}
.stTabs [aria-selected="true"] { color: var(--green); }
.stTabs [data-baseweb="tab-highlight"] { background: var(--green); }

.status-card {
    background: #fff;
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 20px;
}
.status-card .label {
    color: var(--muted);
    font-size: 13px;
    margin-bottom: 6px;
}
.status-card .value {
    color: var(--navy);
    font-family: "Manrope", sans-serif;
    font-size: 24px;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div class="brand">
        <div class="brand-mark">L</div>
        <div class="brand-name">Ledger</div>
    </div>
    """, unsafe_allow_html=True)

page = st.navigation([
    st.Page(dashboard.show, title="Overview", url_path="overview", default=True),
    st.Page(expenses.show, title="Transactions", url_path="transactions"),
    st.Page(budget.show, title="Budget", url_path="budget"),
    st.Page(reports.show, title="Reports", url_path="reports"),
])
page.run()

