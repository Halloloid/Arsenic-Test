import json
import joblib
import numpy as np
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Bengal Basin Arsenic Risk", page_icon="💧", layout="wide")

# ---------- palette ----------
INK, WATER, SAND, ALERT, SAFE = "#0B2530", "#1F6F78", "#E9E4D8", "#D1331F", "#2B7A9B"

st.markdown(f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700&family=IBM+Plex+Sans:wght@400;500&display=swap');
html, body, [class*="css"], .stMarkdown, label {{ font-family: 'IBM Plex Sans', sans-serif; color: {INK}; }}
.stApp {{ background: #F2F6F5; }}
h1, h2, h3 {{ font-family: 'Bricolage Grotesque', sans-serif !important; letter-spacing: -0.02em; color: {INK}; }}
.masthead {{ background: {INK}; color: #F2F6F5; padding: 2rem 2.2rem; border-radius: 6px; margin-bottom: 1.2rem; }}
.masthead h1 {{ color: #F2F6F5; margin: 0 0 .4rem 0; font-size: 2.4rem; }}
.masthead p {{ margin: 0; max-width: 62ch; color: #BFD3D6; line-height: 1.55; }}
.stat {{ background: #fff; border-left: 4px solid {WATER}; padding: .8rem 1rem; border-radius: 4px; }}
.stat b {{ font-family: 'Bricolage Grotesque'; font-size: 1.7rem; display: block; }}
.stat span {{ color: #5A727A; font-size: .85rem; }}
.verdict {{ padding: 1.4rem 1.6rem; border-radius: 6px; color: #fff; }}
.verdict h2 {{ color: #fff !important; margin: 0 0 .3rem 0; }}
.verdict p {{ margin: 0; opacity: .92; }}
.meter {{ height: 14px; background: {SAND}; border-radius: 7px; overflow: hidden; margin: .9rem 0 .3rem; position: relative; }}
.meter div {{ height: 100%; }}
.tick {{ position: absolute; top: -3px; width: 2px; height: 20px; background: {INK}; }}
.stTabs [data-baseweb="tab"] {{ font-family: 'Bricolage Grotesque'; font-size: 1.05rem; }}
.stButton > button {{ background: {WATER}; color: #fff; border: 0; border-radius: 4px; padding: .6rem 1.4rem; font-weight: 500; }}
.stButton > button:hover {{ background: {INK}; color: #fff; }}
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load():
    model = joblib.load("model.pkl")
    meta = json.load(open("meta.json"))
    wells = pd.read_csv("wells.csv")
    return model, meta, wells


try:
    model, meta, wells = load()
except FileNotFoundError:
    st.error("Missing files. Put model.pkl, wells.csv and meta.json in the same folder as app.py "
             "(run export_cell.py at the end of the notebook to create them).")
    st.stop()

thr = meta["threshold"]

st.markdown(f"""
<div class="masthead">
  <h1>Is this well safe to drink from?</h1>
  <p>Arsenic in groundwater poisons slowly, and testing every well costs money.
  This tool estimates which wells in the Bengal basin are likely to exceed the WHO limit of 10 µg/L,
  and shows how to spend a limited testing budget on the wells that matter most.</p>
</div>
""", unsafe_allow_html=True)

c1, c2, c3, c4 = st.columns(4)
unsafe_share = wells["unsafe"].mean() * 100
for col, big, small in [
    (c1, f"{meta['n_wells']:,}", "surveyed wells"),
    (c2, f"{unsafe_share:.0f}%", "above 10 µg/L"),
    (c3, f"{meta['pr_auc']:.2f}", "PR-AUC (block-wise CV)"),
    (c4, meta["best_model"], "model in use"),
]:
    col.markdown(f'<div class="stat"><b>{big}</b><span>{small}</span></div>', unsafe_allow_html=True)

st.write("")
tab1, tab2, tab3, tab4 = st.tabs(["Check a well", "Survey map", "Model results", "Which wells to test next"])

# ---------- Tab 1: single well ----------
with tab1:
    left, right = st.columns([1, 1.2], gap="large")
    lat_lo, lat_hi = meta["lat_range"]
    lon_lo, lon_hi = meta["lon_range"]
    with left:
        st.subheader("Well details")
        lat = st.number_input("Latitude", value=round((lat_lo + lat_hi) / 2, 4), format="%.4f",
                              help=f"Survey covers {lat_lo:.2f} to {lat_hi:.2f}")
        lon = st.number_input("Longitude", value=round((lon_lo + lon_hi) / 2, 4), format="%.4f",
                              help=f"Survey covers {lon_lo:.2f} to {lon_hi:.2f}")
        depth = None
        if "depth" in meta["features"] and meta["depth_range"]:
            d_lo, d_hi = meta["depth_range"]
            depth = st.slider("Well depth (m)", float(d_lo), float(d_hi),
                              float(meta["medians"]["depth"]))
        go = st.button("Check this well")

    with right:
        if go:
            inside = lat_lo <= lat <= lat_hi and lon_lo <= lon <= lon_hi
            if not inside:
                st.warning(f"This location is outside the surveyed area (latitude {lat_lo:.2f} to {lat_hi:.2f}, "
                           f"longitude {lon_lo:.2f} to {lon_hi:.2f}). Enter a location inside it.")
            else:
                vals = {"lat": lat, "lon": lon}
                if depth is not None:
                    vals["depth"] = depth
                x = np.array([[vals.get(f, meta["medians"][f]) for f in meta["features"]]])
                p = float(model.predict_proba(x)[0, 1])
                unsafe = p >= thr
                bg = ALERT if unsafe else SAFE
                title = "Likely unsafe: test this well" if unsafe else "Likely safe"
                note = ("Risk is above the safety cut-off. Treat the water as contaminated until a lab test says otherwise."
                        if unsafe else
                        "Risk is below the safety cut-off. The model can still miss some wells, so a lab test is the only confirmation.")
                st.markdown(f"""
                <div class="verdict" style="background:{bg}">
                  <h2>{title}</h2><p>{note}</p>
                  <div class="meter"><div style="width:{p*100:.0f}%;background:#fff"></div>
                  <span class="tick" style="left:{thr*100:.0f}%"></span></div>
                  <p>Risk score {p:.2f} &nbsp;|&nbsp; safety cut-off {thr:.2f} (the line)</p>
                </div>""", unsafe_allow_html=True)

                m = wells.sample(min(len(wells), 1500), random_state=1)[["lat", "lon", "unsafe"]].copy()
                m["color"] = np.where(m["unsafe"] == 1, "#D1331F55", "#2B7A9B55")
                m["size"] = 300
                pin = pd.DataFrame({"lat": [lat], "lon": [lon], "unsafe": [int(unsafe)],
                                    "color": ["#0B2530"], "size": [2500]})
                st.map(pd.concat([m, pin]), latitude="lat", longitude="lon", color="color", size="size", height=330)
                st.caption("Dark dot: your well. Red: unsafe wells in the survey. Blue: safe wells.")
        else:
            st.info("Enter the location and depth, then choose Check this well.")

# ---------- Tab 2: map ----------
with tab2:
    st.subheader("Where unsafe wells cluster")
    show = st.radio("Show", ["All wells", "Unsafe only", "Safe only"], horizontal=True)
    w = wells.copy()
    if show == "Unsafe only":
        w = w[w.unsafe == 1]
    elif show == "Safe only":
        w = w[w.unsafe == 0]
    w["color"] = np.where(w["unsafe"] == 1, "#D1331F88", "#2B7A9B88")
    w["size"] = 350
    st.map(w, latitude="lat", longitude="lon", color="color", size="size", height=520)
    st.caption("Red: arsenic above 10 µg/L. Blue: at or below 10 µg/L. Data: DPHE/BGS National Hydrochemical Survey.")

# ---------- Tab 3: model ----------
with tab3:
    st.subheader("How well does the model catch unsafe wells?")
    st.write("Scores come from block-wise cross-validation: whole 0.25° map blocks are held out, "
             "so neighbouring wells never leak between training and testing.")
    st.dataframe(pd.DataFrame(meta["metrics"]).set_index("Cut-off").round(3), use_container_width=True)
    a, b, c = st.columns(3)
    a.metric("ROC-AUC", f"{meta['roc_auc']:.3f}")
    b.metric("PR-AUC", f"{meta['pr_auc']:.3f}")
    c.metric("Majority-class baseline accuracy", f"{meta['baseline_acc']:.3f}")
    st.caption(f"The app uses the safety cut-off ({thr:.2f}) instead of 0.5, "
               "chosen so at least 90% of unsafe wells are caught.")

# ---------- Tab 4: bandit ----------
with tab4:
    st.subheader("Spending a limited testing budget")
    st.write("Each policy tests wells in batches and learns from the lab results. "
             "The higher the line, the more unsafe wells found for the same number of tests.")
    curves = pd.DataFrame(meta["curves"], index=meta["budget"])
    curves["Perfect"] = meta["budget"]
    curves.index.name = "Wells tested"
    st.line_chart(curves, height=360)
    st.dataframe(pd.DataFrame(meta["bandit_summary"]).set_index("Policy"), use_container_width=True)
    st.caption("Regret = tests spent on wells that turned out safe. Lower is better.")
