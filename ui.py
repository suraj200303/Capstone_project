import streamlit as st
from urllib.parse import urlparse


CSS = """
<style>
:root {
    --ink: #15233a;
    --muted: #667085;
    --line: #e7ecf3;
    --blue: #1d63cc;
    --blue-dark: #174f9f;
    --blue-soft: #edf4ff;
    --green-soft: #edf8f2;
    --amber-soft: #fff7e6;
    --white: #ffffff;
    --page: #f7f9fc;
    --surface: #ffffff;
    --surface-muted: #fbfcfe;
    --text-muted: #344054;
    --pill-text: #475467;
    --subtle: #f1f4f8;
    --active-border: #bcd1f4;
    --grade-surface: #f4fbf7;
    --grade-border: #cfe8da;
    --emergency-surface: #fff5f5;
    --emergency-border: #f5c7c7;
    --emergency-text: #7a271a;
}

.stApp {
    background:
        radial-gradient(circle at 92% 4%, rgba(77, 136, 219, 0.10), transparent 24rem),
        var(--page);
}

#MainMenu,
header[data-testid="stHeader"],
[data-testid="stAppToolbar"],
[data-testid="stDecoration"] {
    display: none;
}

.block-container {
    max-width: 1180px;
    padding-top: 2rem;
    padding-bottom: 4rem;
}

.topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 1.5rem;
}

.brand {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.brand-mark {
    width: 44px;
    height: 44px;
    border-radius: 14px;
    background: var(--blue);
    color: white;
    display: grid;
    place-items: center;
    font-size: 1.35rem;
    font-weight: 800;
    box-shadow: 0 8px 24px rgba(29, 99, 204, 0.22);
}

.brand-name {
    color: var(--ink);
    font-size: 1.18rem;
    font-weight: 800;
    line-height: 1.1;
}

.brand-subtitle {
    color: var(--muted);
    font-size: 0.78rem;
    margin-top: 0.18rem;
}

.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 0.45rem;
    padding: 0.48rem 0.72rem;
    border: 1px solid #dfe6ef;
    border-radius: 999px;
    background: var(--surface);
    color: var(--pill-text);
    font-size: 0.78rem;
    font-weight: 700;
}

.status-dot {
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #35a36f;
    box-shadow: 0 0 0 3px #daf1e5;
}

.hero {
    border: 1px solid var(--line);
    border-radius: 22px;
    background: var(--surface);
    padding: 2rem;
    margin-bottom: 1rem;
    box-shadow: 0 12px 36px rgba(21, 35, 58, 0.05);
}

.hero-kicker {
    color: var(--blue);
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-size: 0.72rem;
    font-weight: 800;
    margin-bottom: 0.45rem;
}

.hero h1 {
    color: var(--ink);
    font-size: clamp(1.8rem, 4vw, 2.65rem);
    line-height: 1.08;
    margin: 0 0 0.65rem 0;
    letter-spacing: -0.035em;
}

.hero p {
    color: var(--muted);
    max-width: 690px;
    margin: 0;
    line-height: 1.65;
}

.step-row {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 0.75rem;
    margin: 1rem 0;
}

.step {
    display: flex;
    align-items: center;
    gap: 0.65rem;
    border: 1px solid var(--line);
    border-radius: 14px;
    background: var(--surface);
    padding: 0.75rem 0.85rem;
    color: var(--muted);
    font-size: 0.82rem;
    font-weight: 700;
}

.step-number {
    width: 28px;
    height: 28px;
    border-radius: 9px;
    display: grid;
    place-items: center;
    background: var(--subtle);
    color: #7a8699;
}

.step.active {
    border-color: var(--active-border);
    color: var(--blue-dark);
    background: var(--blue-soft);
}

.step.active .step-number {
    background: var(--blue);
    color: white;
}

.panel {
    border: 1px solid var(--line);
    border-radius: 18px;
    background: var(--surface);
    padding: 1.25rem;
    box-shadow: 0 8px 30px rgba(21, 35, 58, 0.04);
}

.panel-title {
    display: flex;
    align-items: center;
    justify-content: space-between;
    color: var(--ink);
    font-size: 1rem;
    font-weight: 800;
    margin-bottom: 0.85rem;
}

.badge {
    display: inline-flex;
    align-items: center;
    border-radius: 999px;
    padding: 0.38rem 0.62rem;
    font-size: 0.72rem;
    font-weight: 800;
}

.badge.blue { background: var(--blue-soft); color: var(--blue-dark); }
.badge.green { background: var(--green-soft); color: #237b51; }
.badge.amber { background: var(--amber-soft); color: #9a6700; }
.badge.red { background: #fff0f0; color: #b42318; }

.summary-text {
    color: var(--text-muted);
    line-height: 1.78;
    white-space: pre-wrap;
}

.source-card {
    border: 1px solid var(--line);
    border-radius: 12px;
    padding: 0.85rem;
    margin-bottom: 0.65rem;
    background: var(--surface-muted);
}

.source-number {
    color: var(--blue);
    font-size: 0.72rem;
    font-weight: 800;
    margin-bottom: 0.25rem;
}

.source-title {
    color: var(--ink);
    font-size: 0.86rem;
    font-weight: 800;
    margin-bottom: 0.3rem;
}

.source-link {
    color: var(--blue);
    font-size: 0.78rem;
    text-decoration: none;
}

.emergency {
    border: 1px solid var(--emergency-border);
    border-radius: 16px;
    background: var(--emergency-surface);
    color: var(--emergency-text);
    padding: 1.1rem;
    line-height: 1.65;
}

.question-card {
    border: 1px solid var(--active-border);
    border-radius: 16px;
    background: var(--blue-soft);
    padding: 1.15rem;
    color: var(--ink);
    font-weight: 750;
    line-height: 1.55;
}

.grade-card {
    display: flex;
    align-items: center;
    gap: 1rem;
    border: 1px solid var(--grade-border);
    border-radius: 16px;
    background: var(--grade-surface);
    padding: 1rem;
}

.grade-letter {
    min-width: 58px;
    height: 58px;
    border-radius: 14px;
    display: grid;
    place-items: center;
    background: #237b51;
    color: white;
    font-size: 1.7rem;
    font-weight: 900;
}

.grade-title {
    color: var(--ink);
    font-weight: 800;
    margin-bottom: 0.25rem;
}

.grade-feedback {
    color: var(--muted);
    font-size: 0.88rem;
    line-height: 1.55;
}

.footer-note {
    color: #98a2b3;
    text-align: center;
    font-size: 0.72rem;
    margin-top: 1.25rem;
}

div[data-testid="stTextInput"] input {
    border-radius: 12px;
    min-height: 48px;
}

div[data-testid="stButton"] button {
    border-radius: 11px;
    min-height: 44px;
    font-weight: 800;
}

.stApp,
.stApp [data-testid="stMarkdownContainer"],
.stApp label,
.stApp [data-testid="stCaptionContainer"] {
    color: var(--ink);
}

.stApp input,
.stApp textarea {
    background-color: var(--surface);
    color: var(--ink);
}

.stApp [data-testid="stButton"] button:not([kind="primary"]),
.stApp [data-testid="stLinkButton"] a {
    background: var(--surface);
    color: var(--ink);
    border-color: var(--line);
}

.stApp [data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--surface);
    border-color: var(--line);
}

.stApp [data-testid="stToggle"] label {
    color: var(--ink);
}
</style>
"""

DARK_THEME_CSS = """
<style>
:root {
    --ink: #e6edf7;
    --muted: #a4b1c3;
    --line: #344257;
    --blue: #79adff;
    --blue-dark: #a8caff;
    --blue-soft: #1e3554;
    --green-soft: #183b30;
    --amber-soft: #493919;
    --white: #111a28;
    --page: #0c1421;
    --surface: #131e2d;
    --surface-muted: #182537;
    --text-muted: #c1ccda;
    --pill-text: #d3deeb;
    --subtle: #243247;
    --active-border: #42638f;
    --grade-surface: #17352b;
    --grade-border: #2e644d;
    --emergency-surface: #3a2024;
    --emergency-border: #784148;
    --emergency-text: #ffd3d6;
}

.stApp {
    background: radial-gradient(circle at 92% 4%, rgba(77, 136, 219, 0.12), transparent 24rem), var(--page);
}

.stApp input,
.stApp textarea {
    border-color: var(--line);
}

.stApp [data-testid="stButton"] button:not([kind="primary"]),
.stApp [data-testid="stLinkButton"] a {
    color: var(--ink);
}

.stApp [data-testid="stVerticalBlockBorderWrapper"] {
    background-color: var(--surface);
}

.stApp [data-testid="stMarkdownContainer"] a {
    color: var(--blue);
}
</style>
"""


def inject_styles(dark_mode=False):
    st.markdown(CSS, unsafe_allow_html=True)
    if dark_mode:
        st.markdown(DARK_THEME_CSS, unsafe_allow_html=True)


def render_topbar():
    brand_column, theme_column, status_column = st.columns([5, 1.5, 2])
    with brand_column:
        st.markdown(
            """
            <div class="brand">
              <div class="brand-mark">+</div>
              <div>
                <div class="brand-name">HealthBot</div>
                <div class="brand-subtitle">Patient education assistant</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with theme_column:
        st.toggle("Dark mode", key="dark_mode")
    with status_column:
        st.markdown(
            '<div class="status-pill"><span class="status-dot"></span> Educational prototype</div>',
            unsafe_allow_html=True,
        )


def render_hero():
    st.markdown(
        """
        <section class="hero">
          <div class="hero-kicker">Trusted, simple, learnable</div>
          <h1>Understand a health topic in plain language.</h1>
          <p>Explore a general health topic, review cited sources, and complete a short comprehension check.</p>
        </section>
        """,
        unsafe_allow_html=True,
    )


def render_steps(current):
    labels = ("Choose topic", "Review sources", "Check understanding")
    items = []
    for index, label in enumerate(labels, start=1):
        active = " active" if index == current else ""
        items.append(
            f'<div class="step{active}"><span class="step-number">{index}</span><span>{label}</span></div>'
        )
    step_html = "".join(items)
    st.markdown(f'<div class="step-row">{step_html}</div>', unsafe_allow_html=True)


def panel(title, content, badge=None, badge_type="blue"):
    badge_html = f'<span class="badge {badge_type}">{badge}</span>' if badge else ""
    st.markdown(
        f'<div class="panel"><div class="panel-title"><span>{title}</span>{badge_html}</div>{content}</div>',
        unsafe_allow_html=True,
    )


def render_summary(summary, mode):
    badge = "Trusted sources" if mode == "tavily" else "General fallback"
    badge_type = "green" if mode == "tavily" else "amber"
    content = f'<div class="summary-text">{summary}</div>'
    panel("Patient-friendly summary", content, badge, badge_type)


def render_sources(search_results):
    st.markdown(
        '<div class="panel-title"><span>Sources</span><span class="badge blue">Citations</span></div>',
        unsafe_allow_html=True,
    )
    source_columns = st.columns(2)
    for index, item in enumerate(search_results, start=1):
        title = item["title"]
        url = item["url"]
        domain = urlparse(url).netloc.replace("www.", "") or "Source"
        with source_columns[(index - 1) % 2]:
            with st.container(border=True):
                st.caption(f"SOURCE {index}  ·  {domain}")
                st.markdown(f"**{title}**")
                st.link_button("Open source", url, use_container_width=True)


def render_emergency():
    st.markdown(
        """
        <div class="emergency">
          <strong>Emergency concern detected</strong><br>
          This chatbot cannot assess emergencies. If you may be experiencing a medical emergency,
          severe or rapidly worsening symptoms, or immediate risk of harm, contact local emergency
          services or seek urgent in-person help now. Do not wait for or rely on this chatbot.
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_question(question):
    st.markdown(
        f'<div class="question-card">{question}</div>',
        unsafe_allow_html=True,
    )


def render_grade(grade, feedback):
    st.markdown(
        f"""
        <div class="grade-card">
          <div class="grade-letter">{grade}</div>
          <div>
            <div class="grade-title">Comprehension result</div>
            <div class="grade-feedback">{feedback}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_footer():
    st.markdown(
        '<div class="footer-note">Educational prototype only. It does not diagnose or replace professional medical care.</div>',
        unsafe_allow_html=True,
    )
