import streamlit as st
import pandas as pd
import numpy as np
import os
from datetime import datetime
import plotly.express as px

st.set_page_config(page_title="Capitalist Fisherman", layout="wide", initial_sidebar_state="expanded")

# Minimal CSS to keep visuals tidy and remove Streamlit chrome that causes UI confusion
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}
.card { background-color: white; border-radius: 12px; padding: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }
</style>
""", unsafe_allow_html=True)

PROJECT_ROOT = os.path.dirname(__file__)
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
os.makedirs(DATA_DIR, exist_ok=True)
SAMPLE_FILE = os.path.join(DATA_DIR, "sample_data.csv")

def load_data():
    if os.path.exists(SAMPLE_FILE):
        df = pd.read_csv(SAMPLE_FILE, parse_dates=["date"])
        return df
    # fallback synthetic data
    dates = pd.date_range(end=datetime.today(), periods=60)
    df = pd.DataFrame({
        "date": dates,
        "price": np.cumsum(np.random.normal(0.5, 2.0, len(dates))) + 100,
        "volume": (np.random.rand(len(dates)) * 1000 + 500).astype(int)
    })
    df.to_csv(SAMPLE_FILE, index=False)
    return df

def save_uploaded_csv(uploaded_file):
    target = os.path.join(DATA_DIR, uploaded_file.name)
    with open(target, "wb") as f:
        f.write(uploaded_file.getbuffer())
    return target

# Sidebar navigation (explicit: avoids streamlit "pages" issues)
st.sidebar.title("Capitalist Fisherman")
nav = st.sidebar.radio("Navigate", [
    "Market Overview",
    "Economic Health",
    "Mission Control",
    "Data Uploader",
    "Settings & Docs",
])

def page_market_overview():
    st.title("Market Overview")
    df = load_data()
    left, right = st.columns([3,1])
    with left:
        st.subheader("Price trend")
        fig = px.line(df, x="date", y="price", title="Price over time")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Quick KPIs")
        latest = df['price'].iloc[-1]
        prev = df['price'].iloc[-2]
        st.metric("Latest Price", f"{latest:.2f}", delta=f"{(latest-prev):+.2f}")
        st.write("Volume (last):", int(df['volume'].iloc[-1]))
    st.markdown("---")
    st.subheader("Recent data sample")
    st.dataframe(df.tail(10))

def page_economic_health():
    st.title("Economic Health")
    df = load_data()
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("Distribution")
        fig = px.histogram(df, x="price", nbins=20, title="Price distribution")
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.subheader("Trend Summary")
        st.write(df.describe())
    st.markdown("---")
    st.info("Economic Health page focuses on aggregated indicators and remains uncluttered.")

def page_mission_control():
    st.title("Mission Control")
    st.markdown("Compact control center for KPIs, actions and task status. This page is intentionally separate to avoid being embedded in other views.")
    df = load_data()
    k1, k2, k3 = st.columns(3)
    with k1:
        st.metric("Active Price", f"{df['price'].iloc[-1]:.2f}", delta=f"{(df['price'].iloc[-1]-df['price'].iloc[-2]):+.2f}")
    with k2:
        st.metric("Avg Volume (30d)", f"{int(df['volume'].tail(30).mean())}")
    with k3:
        st.metric("Data Points", f"{len(df)}")
    st.markdown("### Quick Actions")
    a, b = st.columns(2)
    with a:
        if st.button("Refresh Sample Data"):
            try:
                os.remove(SAMPLE_FILE)
            except:
                pass
            _ = load_data()
            st.success("Sample data refreshed.")
    with b:
        st.download_button("Download latest 30 rows", df.tail(30).to_csv(index=False), "latest_30.csv")
    st.markdown("---")
    st.subheader("Operational tasks")
    st.write("- Check Data Uploader for new CSVs.")
    st.write("- Use Settings to toggle debug info.")

def page_data_uploader():
    st.title("Data Uploader")
    st.markdown("Upload CSV files. They are saved in `data/` and appear in Market Overview.")
    uploaded = st.file_uploader("Upload CSV(s)", type="csv", accept_multiple_files=True)
    if uploaded:
        for up in uploaded:
            target = save_uploaded_csv(up)
            st.success(f"Saved: {os.path.basename(target)}")
    files = sorted(os.listdir(DATA_DIR))
    st.write("Files in data/:")
    st.write(files)
    if st.button("Reload view"):
        st.experimental_rerun()

def page_settings_docs():
    st.title("Settings & Docs")
    debug = st.checkbox("Show debug info", value=False)
    if debug:
        st.write("Project root:", PROJECT_ROOT)
        st.write("Data dir:", DATA_DIR)
    st.markdown("---")
    st.subheader("Phase checklists")
    try:
        with open(os.path.join(PROJECT_ROOT, "docs", "phase1.md"), "r") as f:
            st.markdown("### Phase 1")
            st.markdown(f.read())
        with open(os.path.join(PROJECT_ROOT, "docs", "phase2.md"), "r") as f:
            st.markdown("### Phase 2")
            st.markdown(f.read())
    except Exception:
        st.write("Docs missing. Check docs/ directory.")

# Route
if nav == "Market Overview":
    page_market_overview()
elif nav == "Economic Health":
    page_economic_health()
elif nav == "Mission Control":
    page_mission_control()
elif nav == "Data Uploader":
    page_data_uploader()
else:
    page_settings_docs()
