# ============================================================
# 🌿 ANNAVAHO SROTAS EXPLORER – SIMPLE STABLE VERSION (v13.0)
# ------------------------------------------------------------
# Conceptualized by: Dr. Suma K
# Developed by: Prof. (Dr.) Prasanna Kulkarni
# ============================================================

import streamlit as st
import pandas as pd

st.set_page_config(page_title="Annavaho Srotas Explorer", page_icon="🌿", layout="wide")

# ------------------- LOAD DATA -------------------
@st.cache_data
def load_data(path):
    df = pd.read_excel(path)
    df.columns = df.columns.str.strip()
    return df

file_path = r"E:\person_wise\Suma\AnnaVahaSrotas.xlsx"
df = load_data(file_path)

# Identify symptom columns
sym_a_cols = [c for c in df.columns if c.startswith("sym_a")]
sym_m_cols = [c for c in df.columns if c.startswith("sym_m")]

# Collect all Lakshanas
lakshanas = sorted({
    str(x).strip()
    for col in sym_a_cols
    for x in df[col].dropna().tolist()
})

# ------------------- DICTIONARY -------------------
sym_dict = {}
for i in range(1, len(sym_a_cols) + 1):
    a_col, m_col = f"sym_a{i}", f"sym_m{i}"
    for a, m in zip(df[a_col].dropna(), df[m_col].dropna()):
        sym_dict[str(a).strip()] = str(m).strip()

reverse_dict = {}
for a, m in sym_dict.items():
    reverse_dict.setdefault(m, []).append(a)

# ------------------- STAGE COLORS -------------------
def stage_color(stage):
    if not isinstance(stage, str): return "#777"
    s = stage.lower()
    if "purva" in s: return "#9b59b6"
    if "rupa" in s: return "#f0ad4e"
    if "nidana" in s: return "#d9534f"
    if "samprapti" in s: return "#5cb85c"
    if "vyakti" in s: return "#0275d8"
    return "#999"

# ------------------- SHOW DETAILS -------------------
def show_details(r):
    d = r.get("Clinical_condition", "-")
    m = r.get("means", "-")
    c = r.get("Name_code", "-")
    stag = r.get("Stage_of_the_condition", "-")
    col = stage_color(stag)

    st.markdown(f"""
    <div style='background:#f5f4e8;padding:10px;border-radius:10px;'>
        <b>Disease Code:</b> {c}<br>
        <b>Disease:</b> {d}<br>
        <b>Meaning:</b> {m}
        <span style='background:{col};color:white;padding:3px 10px;border-radius:12px;margin-left:8px;'>
            {stag}
        </span>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Symptoms:")
    for i in range(1, len(sym_a_cols) + 1):
        a_col = f"sym_a{i}"
        m_col = f"sym_m{i}"
        a = r[a_col] if pd.notna(r[a_col]) else ""
        m = r[m_col] if pd.notna(r[m_col]) else ""
        if a or m:
            st.markdown(f"- **{a}** — {m}")

# ------------------- PAGE LAYOUT -------------------
left, center, right = st.columns([1.1, 2.4, 1.1])

# LEFT COLUMN — LAKSHANA DICTIONARY
with left:
    st.header("Lakshana")
    lak = st.selectbox("Select Lakshana:", [""] + lakshanas, key="dict_lak")
    if lak:
        meaning = sym_dict.get(lak, "—")
        st.info(f"Meaning → {meaning}")

# CENTER COLUMN — MAIN EXPLORER
with center:
    st.header("Explorer")

    # ONLY TWO SEARCH MODES
    mode = st.selectbox(
        "Choose Search Mode:",
        ["Explore by Ayurvedic Disease", "Search by Lakshana"],
        key="main_mode"
    )

    # --- Mode 1: Explore by Disease ---
    if mode == "Explore by Ayurvedic Disease":
        dis_list = sorted(df["Clinical_condition"].dropna().unique().tolist())
        dis = st.selectbox("Select Disease:", [""] + dis_list, key="by_dis")
        if dis:
            row = df[df["Clinical_condition"] == dis]
            if not row.empty:
                show_details(row.iloc[0])

    # --- Mode 2: Search by Lakshana ---
    elif mode == "Search by Lakshana":
        search_lak = st.selectbox("Select Lakshana:", [""] + lakshanas, key="search_lak")
        if search_lak:
            matched = []
            for _, r in df.iterrows():
                for col in sym_a_cols:
                    if pd.notna(r[col]) and search_lak.lower() in str(r[col]).lower():
                        matched.append(r)
                        break

            if matched:
                st.success(f"Found {len(matched)} result(s):")
                for r in matched:
                    with st.expander(f"{r['Clinical_condition']} ({r['means']})"):
                        show_details(r)

# RIGHT COLUMN — SYMPTOM DICTIONARY
with right:
    st.header("Symptom")
    sym = st.selectbox("Select Symptom:", [""] + sorted(reverse_dict.keys()), key="dict_sym")
    if sym:
        st.info(f"Lakshana(s) → {', '.join(reverse_dict[sym])}")

# ------------------- FOOTER -------------------
st.markdown("""
<br><hr>
<div style='text-align:center;color:#5a4b36;font-size:16px;'>
<b>Conceptualized by: Dr. Suma K</b><br>
<b>Developed by: Prof. (Dr.) Prasanna Kulkarni</b><br>
<small>For more tools: <a href='https://atharvaayurtech.com/' target='_blank'>atharvaayurtech.com</a></small>
</div>
""", unsafe_allow_html=True)
