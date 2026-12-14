from pathlib import Path
import sys
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "classifier"))

from predict import predict_score
from network_api import get_domain_risk

st.set_page_config(
    page_title="ScamShield | SNA Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual styling ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --ink: #f3f7ff;
    --muted: #c0cde0;
    --line: #344966;
    --cyan: #62ded4;
}
html, body, [class*="css"] {
    font-family: 'Manrope', sans-serif;
}
.stApp {
    background: radial-gradient(ellipse at 12% 0%, #18304f 0%, #0b1423 46%, #080e19 100%);
    color: var(--ink);
}
/* Remove Streamlit's large white top chrome and reclaim vertical space. */
[data-testid="stHeader"] {
    background: rgba(8, 14, 25, 0.96);
    height: 2.8rem;
}
[data-testid="stToolbar"] { right: 1rem; }
[data-testid="stDecoration"] { display: none; }
.block-container {
    max-width: 1450px;
    padding-top: 1.45rem;
    padding-bottom: 2rem;
}
[data-testid="stSidebar"] {
    background: #0d1728;
    border-right: 1px solid #263955;
}
[data-testid="stSidebar"] * { color: #e5edfa; }

.eyebrow {
    color: #62ded4;
    font-size: .7rem;
    font-weight: 800;
    letter-spacing: .18em;
}
.hero {
    font-size: clamp(2.15rem, 4vw, 3.65rem);
    line-height: 1.02;
    font-weight: 800;
    letter-spacing: -.055em;
    color: #f4f7ff;
    margin: .25rem 0 .45rem;
}
.sub {
    color: #c0cde0;
    font-size: .96rem;
    max-width: 850px;
    line-height: 1.55;
}
.section {
    font-size: 1.08rem;
    font-weight: 800;
    color: #f1f6ff;
    margin: .35rem 0 .65rem;
}
.panel {
    background: linear-gradient(145deg, #172840, #111e32);
    border: 1px solid #344966;
    border-radius: 16px;
    padding: 1rem 1.1rem;
}
.metric-label {
    color: #c0cde0;
    font-size: .7rem;
    letter-spacing: .13em;
    font-weight: 800;
}
.pill {
    display: inline-block;
    border-radius: 99px;
    padding: .35rem .75rem;
    font-size: .72rem;
    font-weight: 800;
    letter-spacing: .08em;
}
.high { color: #ffd1d5; background: #542330; border: 1px solid #bd5262; }
.medium { color: #ffe4ad; background: #55401f; border: 1px solid #b58b3d; }
.low { color: #b9f5d8; background: #194635; border: 1px solid #3ba879; }
.mono {
    font-family: 'DM Mono', monospace;
    color: #d5e1f1;
    font-size: .82rem;
}
div.stButton > button[kind="primary"] {
    background: linear-gradient(90deg, #27bcb5, #66dfcf);
    color: #07151e;
    border: 0;
    border-radius: 11px;
    font-weight: 800;
    min-height: 2.8rem;
}
div.stButton > button[kind="primary"]:hover {
    color: #07151e;
    border: 0;
}
div.stButton > button {
    border-radius: 11px;
    min-height: 2.8rem;
}
div.stButton > button[kind="secondary"] {
    background: #172840 !important;
    color: #e8f0fc !important;
    border: 1px solid #49617f !important;
    font-weight: 700;
}
div.stButton > button[kind="secondary"]:hover {
    background: #223954 !important;
    color: #ffffff !important;
    border-color: #62ded4 !important;
}
.stTextArea textarea {
    background: #0c1728 !important;
    color: #f3f7ff !important;
    border: 1px solid #49617f !important;
    border-radius: 13px !important;
    font-size: .96rem !important;
}
.stTextArea textarea::placeholder { color: #aebdd2 !important; opacity: 1; }
div[data-testid="stMetric"] {
    background: #0e1b2e;
    border: 1px solid #405775;
    padding: .85rem;
    border-radius: 13px;
}
div[data-testid="stMetricLabel"] p { color: #c6d3e5 !important; }
div[data-testid="stMetricValue"] { color: #ffffff !important; }
div[data-testid="stAlert"] { border-radius: 12px; }
hr { border-color: #344966 !important; }
</style>
""", unsafe_allow_html=True)

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown('<div class="eyebrow">SNA · THREAT INTELLIGENCE</div>', unsafe_allow_html=True)
    st.title("🛡️ ScamShield")
    st.caption("AI-powered phishing & scam detection")
    st.divider()
    st.subheader("How it works")
    st.markdown("""
**01 · Content intelligence**  
The trained ML classifier estimates scam probability from message text.

**02 · Network intelligence**  
Domains and phone numbers are checked against known network hubs.

**03 · Score fusion**  
When a known hub is found, content and network scores are averaged. Otherwise, the classifier score is used alone.
""")
    st.divider()
    st.markdown("**Risk thresholds**")
    st.markdown(
        '<span class="pill high">HIGH ≥ 0.70</span><br><br>'
        '<span class="pill medium">MEDIUM 0.50–0.69</span><br><br>'
        '<span class="pill low">LOW < 0.50</span>',
        unsafe_allow_html=True,
    )
    st.caption("No network match does not mean a message is safe.")

# ---------- Page heading and message input ----------
st.markdown('<div class="eyebrow">SOCIAL NETWORK ANALYSIS · CYBERSECURITY</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="hero">See the threat. <span style="color:#62ded4">Stop the scam.</span></div>',
    unsafe_allow_html=True,
)
st.markdown(
    '<div class="sub">Analyze suspicious SMS messages, emails and links using machine learning and network intelligence. '
    'Paste a message to generate an explainable risk assessment.</div>',
    unsafe_allow_html=True,
)
st.write("")

st.markdown('<div class="section">Message inspection</div>', unsafe_allow_html=True)
message = st.text_area(
    "Paste SMS or email",
    height=115,
    placeholder="Example: ALERT: Your account is suspended. Verify now at https://example.com",
    label_visibility="collapsed",
)
button_col, clear_col, hint_col = st.columns([1, 1, 3])
with button_col:
    analyze = st.button("🔍  Analyze message", type="primary", use_container_width=True)
with clear_col:
    clear = st.button("↻  Clear", use_container_width=True)
with hint_col:
    st.caption("Tip: Use a sample message below, or paste a suspicious message you received.")

if clear:
    st.session_state.pop("result", None)
    st.rerun()

if analyze:
    if not message.strip():
        st.warning("Paste a message before running the analysis.")
    else:
        try:
            with st.spinner("Running content and network analysis..."):
                content = float(predict_score(message))
                network = get_domain_risk(message)
                network_score = network.get("risk")
                matches = network.get("matches", [])
                final = content if network_score is None else (content + float(network_score)) / 2

                if final >= .7:
                    label, css, icon = "HIGH RISK", "high", "🚨"
                    advice = "Strong scam indicators detected. Do not click links or share sensitive information."
                elif final >= .5:
                    label, css, icon = "MEDIUM RISK", "medium", "⚠️"
                    advice = "Suspicious signals detected. Verify the sender independently before taking action."
                else:
                    label, css, icon = "LOW RISK", "low", "✓"
                    advice = "Fewer scam indicators were detected. A low score is not a guarantee of safety."

                st.session_state.result = dict(
                    content=content,
                    network=network_score,
                    final=final,
                    label=label,
                    css=css,
                    icon=icon,
                    advice=advice,
                    matches=matches,
                    message=message,
                )
        except Exception as e:
            st.error("Analysis failed. Confirm dependencies and model files are installed.")
            with st.expander("Technical details"):
                st.exception(e)

# ---------- Results: immediately below the input ----------
r = st.session_state.get("result")
if r:
    st.write("")
    st.markdown('<div class="section">Analysis report · Live assessment</div>', unsafe_allow_html=True)
    pct = r["final"] * 100
    color = "#f16c75" if r["css"] == "high" else "#e8ae4f" if r["css"] == "medium" else "#4dcc98"

    result_col, signals_col = st.columns([1, 1.45], gap="medium")
    with result_col:
        st.markdown(f"""
<div class="panel">
  <div class="metric-label">COMBINED THREAT ASSESSMENT</div>
  <div style="margin:.75rem 0"><span style="font-size:1.35rem">{r['icon']}</span>
    <span class="pill {r['css']}">{r['label']}</span></div>
  <div style="font-size:3.15rem;font-weight:800;letter-spacing:-.06em;color:#ffffff;line-height:1.05">
    {pct:.1f}<span style="font-size:1.2rem;color:#c0cde0">%</span>
  </div>
  <div style="color:#c0cde0;font-size:.82rem;margin-top:.25rem">Estimated scam probability</div>
  <div style="height:9px;background:#344966;border-radius:9px;margin:.9rem 0;overflow:hidden">
    <div style="height:9px;width:{pct:.2f}%;background:{color}"></div>
  </div>
  <p style="color:#e0e9f5;line-height:1.5;margin-bottom:0">{r['advice']}</p>
</div>
""", unsafe_allow_html=True)

    with signals_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="metric-label">SIGNAL BREAKDOWN</div>', unsafe_allow_html=True)
        x, y = st.columns(2)
        x.metric("Content model", f"{r['content']:.3f}")
        y.metric("Network intelligence", "No match" if r["network"] is None else f"{r['network']:.3f}")
        if r["network"] is None:
            st.info("No known hub matched. The final score uses the classifier alone.")
            formula = f"{r['content']:.3f} (classifier only)"
        else:
            st.success("Known network indicator found. Final score is the average of both signals.")
            formula = f"({r['content']:.3f} + {r['network']:.3f}) / 2"
        st.markdown(f'<div class="mono">Fusion: {formula} = {r["final"]:.3f}</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown('<div class="section" style="margin-top:.9rem">Threat signal dashboard</div>', unsafe_allow_html=True)
        import pandas as pd
        chart_values = {
            "Signal": ["Content model", "Network intelligence", "Combined score"],
            "Score": [
                float(r["content"]),
                float(r["network"]) if r["network"] is not None else 0.0,
                float(r["final"]),
            ],
        }
        chart_df = pd.DataFrame(chart_values).set_index("Signal")
        st.bar_chart(chart_df, y="Score", height=190, use_container_width=True)
        if r["network"] is None:
            st.caption("Network score is shown as 0 here because no known hub matched; the combined score uses the content model alone.")

    if r["matches"]:
        st.markdown('<div class="section" style="margin-top:1rem">Network matches</div>', unsafe_allow_html=True)
        for m in r["matches"]:
            with st.container(border=True):
                c1, c2, c3 = st.columns([1.5, 1, 1])
                c1.markdown(f"**{m.get('hub', 'Known indicator')}**")
                c1.caption(f"{str(m.get('type', 'indicator')).title()} · Cluster {m.get('cluster', '—')}")
                c2.metric("Observed scam rate", f"{float(m.get('scam_rate', 0)):.1%}")
                c3.metric("Messages observed", f"{m.get('n_messages', 0):,}")

    with st.expander("View analyzed message"):
        st.code(r["message"])

# ---------- Supporting project information, below the result ----------
with st.expander("How the detection pipeline works"):
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown("**01 · Content model**")
        st.write("TF-IDF features and engineered message signals estimate scam probability.")
    with p2:
        st.markdown("**02 · Network model**")
        st.write("Known domains and phone numbers are checked against the SNA hub data.")
    with p3:
        st.markdown("**03 · Score fusion**")
        st.write("When a known hub is matched, the two scores are averaged. Otherwise, the classifier score is used alone.")

st.markdown('<div class="section" style="margin-top:1.2rem">Social network intelligence</div>', unsafe_allow_html=True)
st.markdown(
    '<p style="color:#c0cde0">Messages that share domains or phone numbers become connected in the network. '
    'Communities and frequently reused indicators can help reveal coordinated campaigns.</p>',
    unsafe_allow_html=True,
)
graph = ROOT / "graph_visual.png"
if graph.exists():
    st.image(str(graph), caption="Project network graph — shared indicators and detected communities", use_container_width=True)
else:
    st.warning("graph_visual.png was not found in the repository root.")

st.markdown(
    '<div style="border-top:1px solid #344966;margin-top:1.5rem;padding-top:1rem;color:#aebdd2;font-size:.75rem">'
    'SCAMSHIELD · SNA MINI PROJECT · Risk scores are model estimates, not definitive proof. '
    'Verify suspicious messages independently.</div>',
    unsafe_allow_html=True,
)
