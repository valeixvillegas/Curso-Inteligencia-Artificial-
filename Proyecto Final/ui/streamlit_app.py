import html
import os
import re

import httpx
import streamlit as st

API = os.getenv("API_URL", "http://localhost:8000")

st.set_page_config(page_title="Asesor de componentes de PC", page_icon="🖥️", layout="wide")

TIERS = [("Baja", "#4ade80"), ("Media", "#38bdf8"), ("Alta", "#a78bfa"), ("Ultra", "#fb923c")]
EXAMPLES = [
    ("🎮 Tarjeta de video", "¿Qué memoria y consumo tiene la RTX 5070 y con qué placas madre hace sinergia?"),
    ("⚡ Fuente de poder", "¿Qué fuente de poder me conviene para una PC de gama Ultra?"),
    ("🧠 Procesador", "Tengo una RTX 5060 y un Core i3, ¿qué procesador se recomienda?"),
    ("🧩 Memoria RAM", "¿Qué memoria RAM recomiendas para la gama Alta?"),
]

st.markdown(
    """
<style>
.block-container {padding-top: 4rem; max-width: 1100px;}
#MainMenu, footer, [data-testid="stToolbar"] {visibility: hidden;}
.hero {padding: 1.6rem 1.8rem; border-radius: 18px; margin-bottom: 1.2rem;
  background: radial-gradient(1200px 300px at 0% 0%, rgba(124,156,255,.22), transparent 60%),
              linear-gradient(135deg, #1b2236 0%, #121722 100%);
  border: 1px solid rgba(255,255,255,.08);}
.hero h1 {margin: 0 0 .25rem 0; font-size: 2.1rem; letter-spacing: -.02em; padding: 0;}
.hero p {margin: 0 0 1rem 0; color: #aab3c5; font-size: 1.02rem;}
.chip {display: inline-block; padding: .22rem .8rem; margin: 0 .45rem .3rem 0; border-radius: 999px;
  font-size: .82rem; font-weight: 600; border: 1px solid; background: rgba(255,255,255,.03);}
.status {display: flex; align-items: center; gap: .55rem; padding: .6rem .8rem; border-radius: 12px;
  background: rgba(255,255,255,.04); border: 1px solid rgba(255,255,255,.07); font-size: .9rem;}
.dot {width: 10px; height: 10px; border-radius: 50%; display: inline-block;}
.src {display: block; padding: .3rem .6rem; margin: .25rem 0; border-radius: 8px; font-size: .8rem;
  background: rgba(124,156,255,.08); color: #c5d0ee;}
.cite {padding: .9rem 1rem; margin: .55rem 0; border-radius: 14px; border: 1px solid rgba(255,255,255,.08);
  background: #141926;}
.cite-head {display: flex; justify-content: space-between; align-items: center; gap: 1rem; margin-bottom: .45rem;}
.cite-num {display: inline-block; min-width: 1.7rem; text-align: center; margin-right: .5rem; padding: .05rem .4rem;
  border-radius: 8px; background: #7c9cff; color: #0e1117; font-weight: 700; font-size: .85rem;}
.cite-src {font-weight: 600; font-size: .92rem;}
.cite-meta {color: #8b95a9; font-size: .78rem; margin-left: .4rem;}
.bar {height: 6px; width: 120px; border-radius: 6px; background: rgba(255,255,255,.1); overflow: hidden;}
.bar > div {height: 100%; border-radius: 6px;}
.score {font-size: .8rem; color: #c5cde0; font-variant-numeric: tabular-nums; white-space: nowrap;}
.cite-text {color: #b8c0d2; font-size: .9rem; line-height: 1.55;}
.abstain {padding: 1rem 1.2rem; border-radius: 14px; border: 1px solid rgba(251,191,36,.35);
  background: rgba(251,191,36,.08); color: #fde68a;}
.abstain b {display: block; margin-bottom: .2rem;}
div[data-testid="stButton"] > button {border-radius: 12px; height: auto; min-height: 2.6rem; padding: .7rem .9rem;}
div[data-testid="stButton"] > button p {white-space: normal; text-align: left; line-height: 1.45;}
div[data-testid="stButton"] > button div {justify-content: flex-start;}
[data-testid="stChatMessage"] {border-radius: 14px;}
</style>
""",
    unsafe_allow_html=True,
)


def call(method: str, route: str, quiet: bool = False, **kwargs):
    try:
        r = httpx.request(method, API + route, timeout=300, **kwargs)
    except httpx.HTTPError:
        if not quiet:
            st.error(f"No se pudo conectar con la API en {API}. ¿Está corriendo uvicorn?")
        return None
    if r.is_success:
        return r.json()
    try:
        detail = r.json().get("detail", r.text)
    except ValueError:
        detail = r.text
    if not quiet:
        st.error(f"Error {r.status_code}: {detail}")
    return None


def score_color(score: float) -> str:
    return "#4ade80" if score >= 0.7 else "#facc15" if score >= 0.6 else "#fb923c"


def with_badges(text: str) -> str:
    """Convierte las citas [n] del modelo en insignias de Streamlit (sin HTML del modelo)."""
    return re.sub(r"\[(\d{1,2})\]", r":blue-badge[\1]", text)


def show(result: dict):
    if result["abstained"]:
        st.markdown(
            f'<div class="abstain"><b>Sin evidencia suficiente</b>{html.escape(result["answer"])}</div>',
            unsafe_allow_html=True,
        )
        return
    st.markdown(with_badges(result["answer"]))
    cites = result["citations"]
    with st.expander(f"📚 Fragmentos usados ({len(cites)})", expanded=True):
        for n, c in enumerate(cites, 1):
            pct = max(0, min(100, round(c["score"] * 100)))
            st.markdown(
                f"""<div class="cite"><div class="cite-head"><div>
<span class="cite-num">{n}</span><span class="cite-src">{html.escape(c['source'])}</span>
<span class="cite-meta">fragmento {c['chunk']}</span></div>
<div style="display:flex;align-items:center;gap:.6rem"><div class="bar"><div style="width:{pct}%;background:{score_color(c['score'])}"></div></div>
<span class="score">score {c['score']:.3f}</span></div></div>
<div class="cite-text">{html.escape(c['text'])}</div></div>""",
                unsafe_allow_html=True,
            )


# ---------- Encabezado ----------
chips = "".join(f'<span class="chip" style="color:{c};border-color:{c}55">{n}</span>' for n, c in TIERS)
st.markdown(
    f"""<div class="hero"><h1>🖥️ Asesor de componentes de PC</h1>
<p>Pregunta por tarjetas de video, procesadores, RAM, fuentes, gabinetes y placas madre.
Las respuestas salen solo de los documentos indexados y traen sus citas.</p>{chips}</div>""",
    unsafe_allow_html=True,
)

health = call("GET", "/health", quiet=True)

# ---------- Barra lateral ----------
with st.sidebar:
    st.markdown("### Estado")
    if health is None:
        st.markdown('<div class="status"><span class="dot" style="background:#f87171"></span>API sin conexión</div>',
                    unsafe_allow_html=True)
        st.caption(f"Inicia la API: `uvicorn app.main:app --port 8000` ({API})")
    else:
        n = health.get("chunks", 0)
        color = "#4ade80" if n else "#facc15"
        label = f"API en línea · {n} chunks" if n else "API en línea · índice vacío"
        st.markdown(f'<div class="status"><span class="dot" style="background:{color}"></span>{label}</div>',
                    unsafe_allow_html=True)
        if health.get("sources"):
            st.markdown("".join(f'<span class="src">📄 {html.escape(s)}</span>' for s in health["sources"]),
                        unsafe_allow_html=True)

    st.markdown("### Documentos")
    tab_load, tab_teach = st.tabs(["Cargar", "Enseñar"])
    result = None
    with tab_load:
        files = st.file_uploader("PDF, Markdown o texto", type=["pdf", "md", "txt"],
                                 accept_multiple_files=True, label_visibility="collapsed")
        if st.button("Indexar archivos", disabled=not files, use_container_width=True, type="primary"):
            with st.spinner("Indexando..."):
                result = call("POST", "/ingest", files=[("files", (f.name, f.getvalue())) for f in files])
        if st.button("Indexar corpus de ejemplo", use_container_width=True):
            with st.spinner("Indexando..."):
                result = call("POST", "/ingest", data={"path": "."})
        if result:
            st.success(f"{result['documents']} documentos · {result['chunks']} chunks")
            for s in result["skipped"]:
                st.warning(s)
    with tab_teach:
        topic = st.text_input("Título de la nota")
        note = st.text_area("Información nueva", height=130)
        if st.button("Guardar nota", use_container_width=True):
            if not topic.strip() or not note.strip():
                st.warning("Escribe el título y la información.")
            else:
                name = "nota_" + "".join(ch if ch.isalnum() else "_" for ch in topic.strip().lower()) + ".md"
                if call("POST", "/ingest", files=[("files", (name, f"# {topic}\n\n{note}".encode("utf-8")))]):
                    st.success("Nota aprendida.")

    st.markdown("### Búsqueda")
    top_k = st.slider("Fragmentos a recuperar (top_k)", 1, 10, 4)
    if st.button("🗑️ Limpiar conversación", use_container_width=True):
        st.session_state["history"] = []
        st.rerun()

# ---------- Conversación ----------
history = st.session_state.setdefault("history", [])
pending = st.session_state.pop("pending", None)

if health is not None and not health.get("chunks"):
    st.info("El índice está vacío. Pulsa **Indexar corpus de ejemplo** en la barra lateral para empezar.")

if not history and pending is None:
    st.markdown("##### Prueba con una pregunta")
    cols = st.columns(2)
    for i, (title, q) in enumerate(EXAMPLES):
        if cols[i % 2].button(f"**{title}**\n\n{q}", key=f"ex{i}", use_container_width=True):
            st.session_state["pending"] = q
            st.rerun()

for question, answer in history:
    st.chat_message("user").write(question)
    with st.chat_message("assistant", avatar="🖥️"):
        show(answer)

typed = st.chat_input("Ejemplo: ¿Qué placa madre va bien con una RTX 5070?")
if typed is not None and not typed.strip():
    st.warning("La pregunta está en blanco.")
question = pending or (typed.strip() if typed and typed.strip() else None)

if question:
    st.chat_message("user").write(question)
    with st.chat_message("assistant", avatar="🖥️"):
        with st.spinner("Buscando evidencia..."):
            answer = call("POST", "/query", json={"question": question, "top_k": top_k})
        if answer:
            history.append((question, answer))
            show(answer)
