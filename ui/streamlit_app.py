import html
import json

import requests
import streamlit as st

st.set_page_config(
    page_title="Intelligent RCA Console",
    layout="wide",
    page_icon="🛰️",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header[data-testid="stHeader"] {
        background: rgba(14, 17, 23, 0.85);
        backdrop-filter: blur(8px);
        height: 2.875rem;
    }
    section.main {
        scroll-padding-top: 5rem;
    }
    .stAppViewContainer .main .block-container {
        padding-top: 4rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }
    h1 {
        font-size: 1.85rem !important;
        color: #93c5fd !important;
        padding-top: 0 !important;
        margin-top: 0 !important;
    }
    div[data-testid="stCaptionContainer"] p {
        color: #94a3b8 !important;
        font-size: 0.95rem !important;
    }
    .meta-badge {
        display:inline-block; background:rgba(59,130,246,0.15); color:#93c5fd;
        padding:5px 12px; border-radius:999px; font-size:0.82rem; margin:0 8px 8px 0;
        border:1px solid rgba(59,130,246,0.25);
    }
    .hero-banner {
        border-radius:14px; padding:18px 22px; margin-bottom:1.25rem;
        border:1px solid rgba(255,255,255,0.08);
    }
    .hero-critical { background:linear-gradient(90deg,rgba(185,28,28,0.25),rgba(185,28,28,0.08)); border-left:5px solid #ef4444; }
    .hero-major { background:linear-gradient(90deg,rgba(194,65,12,0.25),rgba(194,65,12,0.08)); border-left:5px solid #f97316; }
    .hero-warning { background:linear-gradient(90deg,rgba(161,98,7,0.25),rgba(161,98,7,0.08)); border-left:5px solid #eab308; }
    .hero-info { background:linear-gradient(90deg,rgba(71,85,105,0.25),rgba(71,85,105,0.08)); border-left:5px solid #64748b; }
    .hero-title { font-size:1.35rem; font-weight:700; margin:0 0 6px 0; color:#f8fafc; }
    .hero-meta { color:#cbd5e1; font-size:0.92rem; }
    .report-card {
        background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);
        border-radius:14px; padding:20px 22px; margin-bottom:16px; height:100%;
    }
    .report-card h4 {
        margin:0 0 12px 0; font-size:0.78rem; letter-spacing:0.08em;
        text-transform:uppercase; color:#94a3b8; font-weight:700;
    }
    .report-card p, .report-card li { color:#e2e8f0; line-height:1.65; font-size:0.98rem; }
    .root-cause-box {
        background:rgba(239,68,68,0.08); border:1px solid rgba(239,68,68,0.2);
        border-radius:10px; padding:14px 16px; color:#fecaca; line-height:1.6;
    }
    .impact-box {
        background:rgba(234,179,8,0.08); border:1px solid rgba(234,179,8,0.2);
        border-radius:10px; padding:14px 16px; color:#fde68a; line-height:1.6;
    }
    .check-item {
        background:rgba(59,130,246,0.08); border:1px solid rgba(59,130,246,0.18);
        border-radius:10px; padding:12px 14px; margin-bottom:10px; color:#bfdbfe;
        font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size:0.88rem;
    }
    .step-row {
        display:flex; gap:14px; align-items:flex-start;
        background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.06);
        border-radius:12px; padding:14px 16px; margin-bottom:10px;
    }
    .step-num {
        flex-shrink:0; min-width:32px; height:32px; line-height:32px;
        text-align:center; border-radius:999px; background:#2563eb; color:white;
        font-weight:700; font-size:0.9rem;
    }
    .step-body { color:#e2e8f0; line-height:1.55; }
    .step-body strong { color:#f8fafc; display:block; margin-bottom:4px; }
    .step-rationale { color:#94a3b8; font-size:0.9rem; }
    .input-panel {
        background:rgba(255,255,255,0.02); border:1px solid rgba(255,255,255,0.08);
        border-radius:14px; padding:18px 20px; margin-bottom:18px;
    }
    div[data-testid="stMetric"] {
        background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.08);
        border-radius:12px; padding:12px 14px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Intelligent RCA Console")
st.caption("Telecom log analysis · LangGraph agent · Root cause & remediation")
st.markdown("<div style='margin-bottom: 1rem;'></div>", unsafe_allow_html=True)

API_BASE = st.sidebar.text_input("API Base URL", "http://127.0.0.1:8080/api/v1")


def api_get(path: str):
    return requests.get(f"{API_BASE}{path}", timeout=30)


def api_post(path: str, payload: dict):
    return requests.post(f"{API_BASE}{path}", json=payload, timeout=600)


def hero_class(sev: str) -> str:
    return {
        "CRITICAL": "hero-critical",
        "MAJOR": "hero-major",
        "WARNING": "hero-warning",
    }.get(sev, "hero-info")


def esc(text: str) -> str:
    return html.escape(str(text or ""))


def render_report(result: dict) -> None:
    sev = result.get("severity", "INFO")
    category = result.get("category", "UNKNOWN")
    confidence = result.get("confidence_score", 0)
    incident_id = result.get("incident_id", "N/A")

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Severity", sev)
    m2.metric("Category", category)
    m3.metric("Confidence", f"{confidence:.0f}%")
    m4.metric("Incident ID", incident_id)

    st.markdown(
        f'<div class="hero-banner {hero_class(sev)}">'
        f'<div class="hero-title">{sev} · {category} Incident</div>'
        f'<div class="hero-meta">Incident {incident_id} · '
        f'{confidence:.0f}% confidence · AI-powered root cause analysis complete</div>'
        f"</div>",
        unsafe_allow_html=True,
    )

    st.markdown(
        f'<div class="report-card"><h4>Executive Summary</h4>'
        f'<p>{esc(result.get("executive_summary", ""))}</p></div>',
        unsafe_allow_html=True,
    )

    rc_col, impact_col = st.columns(2, gap="large")
    with rc_col:
        st.markdown(
            f'<div class="report-card"><h4>Root Cause</h4>'
            f'<div class="root-cause-box">{esc(result.get("root_cause", ""))}</div></div>',
            unsafe_allow_html=True,
        )
    with impact_col:
        st.markdown(
            f'<div class="report-card"><h4>Business Impact</h4>'
            f'<div class="impact-box">{esc(result.get("impact_assessment", ""))}</div></div>',
            unsafe_allow_html=True,
        )

    st.markdown(
        f'<div class="report-card"><h4>Error Summary</h4>'
        f'<p>{esc(result.get("error_summary", ""))}</p></div>',
        unsafe_allow_html=True,
    )

    check_locations = result.get("check_locations") or []
    actions = result.get("recommended_actions") or []

    if check_locations or actions:
        loc_col, act_col = st.columns(2, gap="large")
        with loc_col:
            if check_locations:
                checks_html = "".join(f'<div class="check-item">{esc(loc)}</div>' for loc in check_locations)
                st.markdown(
                    f'<div class="report-card"><h4>Where to Check</h4>{checks_html}</div>',
                    unsafe_allow_html=True,
                )
        with act_col:
            if actions:
                steps_html = ""
                for action in actions:
                    auto = ' <span style="color:#86efac;">· automatable</span>' if action.get("automation_possible") else ""
                    steps_html += (
                        f'<div class="step-row"><div class="step-num">{action["priority"]}</div>'
                        f'<div class="step-body"><strong>{esc(action["action"])}{auto}</strong>'
                        f'<div class="step-rationale">{esc(action["rationale"])}</div></div></div>'
                    )
                st.markdown(
                    f'<div class="report-card"><h4>Mitigation Steps</h4>{steps_html}</div>',
                    unsafe_allow_html=True,
                )

    detail1, detail2 = st.columns(2, gap="large")
    with detail1:
        with st.expander("Evidence from logs", expanded=False):
            for item in result.get("evidence", []):
                st.code(
                    f"[{item.get('level') or 'LOG'}] {item.get('timestamp') or ''} "
                    f"{item.get('component') or ''} {item.get('message')}",
                    language="log",
                )
    with detail2:
        with st.expander("Agent trace & runbooks", expanded=False):
            for step in result.get("agent_steps", []):
                st.markdown(f"- {step}")
            if result.get("runbooks_used"):
                st.markdown("**Runbooks used:** " + ", ".join(result["runbooks_used"]))

    st.download_button(
        "Download RCA Report (JSON)",
        data=json.dumps(result, indent=2),
        file_name=f"{incident_id}.json",
        mime="application/json",
        use_container_width=True,
    )


with st.sidebar:
    st.subheader("Platform Status")
    try:
        health = api_get("/health").json()
        st.success("API Online")
        st.caption(f"Model: {health.get('llm_model')}")
        st.caption(f"Engine: {health.get('agent_engine')}")
    except Exception as exc:  # noqa: BLE001
        st.error("API Offline")
        st.caption(str(exc))
        st.stop()

    st.divider()
    st.subheader("Incident Metadata")
    service_name = st.text_input("Service Name", "cog-provisioning-gateway")
    environment = st.text_input("Environment", "production")
    transaction_id = st.text_input("Transaction ID", "")
    incident_context = st.text_area("Incident Context", height=80)


st.markdown('<div class="input-panel">', unsafe_allow_html=True)
st.subheader("Log Input")

tab_test, tab_upload, tab_paste = st.tabs(["Test Logs", "Upload File", "Paste Logs"])

log_text = st.session_state.get("log_text", "")
selected_meta = st.session_state.get("selected_meta", {})

with tab_test:
    t1, t2 = st.columns([3, 1])
    with t1:
        samples_resp = api_get("/test-logs")
        if samples_resp.status_code == 200:
            samples = samples_resp.json()
            labels = {s["id"]: f"{s['id'].upper()} — {s['title']}" for s in samples}
            picked_id = st.selectbox(
                "Choose a test incident log",
                list(labels.keys()),
                format_func=lambda x: labels[x],
                label_visibility="collapsed",
            )
        else:
            st.error(samples_resp.text)
            picked_id = None
    with t2:
        load_clicked = st.button("Load Log", type="secondary", use_container_width=True)

    if load_clicked and picked_id:
        resp = api_get(f"/test-logs/{picked_id}")
        if resp.status_code == 200:
            body = resp.json()
            st.session_state["log_text"] = body["content"]
            st.session_state["selected_meta"] = body
            log_text = body["content"]
            selected_meta = body

with tab_upload:
    uploaded = st.file_uploader("Upload .log / .txt / .json", type=["log", "txt", "json"])
    if uploaded:
        content = uploaded.read().decode("utf-8")
        st.session_state["log_text"] = content
        st.session_state["selected_meta"] = {"title": uploaded.name, "source": "upload"}
        log_text = content
        selected_meta = st.session_state["selected_meta"]

with tab_paste:
    pasted = st.text_area(
        "Paste raw logs",
        height=160,
        placeholder="Paste ERROR / WARN log lines here...",
        value=st.session_state.get("paste_buffer", ""),
        key="paste_buffer",
    )
    if pasted.strip():
        st.session_state["log_text"] = pasted
        st.session_state["selected_meta"] = {"title": "Pasted logs", "source": "paste"}
        log_text = pasted
        selected_meta = st.session_state["selected_meta"]

if selected_meta:
    badges = []
    if selected_meta.get("category"):
        badges.append(f"Category: {selected_meta['category']}")
    if selected_meta.get("service"):
        badges.append(f"Service: {selected_meta['service']}")
    if selected_meta.get("title"):
        badges.append(selected_meta["title"])
    if badges:
        st.markdown("".join(f'<span class="meta-badge">{b}</span>' for b in badges), unsafe_allow_html=True)

preview_col, action_col = st.columns([4, 1])
with preview_col:
    with st.expander("Log preview", expanded=bool(log_text.strip())):
        if log_text.strip():
            st.code(log_text[:5000], language="log")
        else:
            st.caption("Load a test log, upload a file, or paste logs to begin.")
with action_col:
    st.write("")
    st.write("")
    run = st.button("Run RCA Agent", type="primary", use_container_width=True)

st.markdown("</div>", unsafe_allow_html=True)

if run:
    if not log_text.strip():
        st.error("No logs loaded.")
    else:
        with st.spinner("Analyzing logs with the RCA agent..."):
            payload = {
                "logs": log_text,
                "service_name": service_name or None,
                "environment": environment or None,
                "transaction_id": transaction_id or None,
                "incident_context": incident_context or None,
            }
            response = api_post("/analyze", payload)

        if response.status_code != 200:
            st.error(f"API error {response.status_code}: {response.text}")
        else:
            st.session_state["last_result"] = response.json()

result = st.session_state.get("last_result")
if result:
    st.divider()
    st.subheader("Analysis Report")
    render_report(result)
elif not run:
    st.info("Load logs and click **Run RCA Agent** to generate a full-width RCA report.")
