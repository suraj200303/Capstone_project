from pathlib import Path
import os
import re

import streamlit as st
from dotenv import load_dotenv
from google import genai
from google.genai import types
from langchain_community.tools.tavily_search import TavilySearchResults

import ui


CONFIG_PATH = Path(__file__).resolve().parent / "config.env"
load_dotenv(CONFIG_PATH, override=True)

TRUSTED_DOMAINS = [
    "medlineplus.gov",
    "nhs.uk",
    "mayoclinic.org",
    "cdc.gov",
    "who.int",
]
RED_FLAG_PHRASES = (
    "chest pain",
    "tightness in my chest",
    "trouble breathing",
    "difficulty breathing",
    "can't breathe",
    "severe bleeding",
    "unconscious",
    "signs of a stroke",
    "face drooping",
    "sudden weakness",
    "suicidal",
    "kill myself",
    "overdose",
)


def require_api_key(name):
    value = os.getenv(name, "").strip().strip('"').strip("'")
    if not value or value.lower().startswith("your-"):
        raise RuntimeError(f"{name} is missing or still a placeholder.")
    return value


def call_gemini(prompt):
    api_key = require_api_key("GEMINI_API_KEY")
    with genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=30_000),
    ) as client:
        response = client.interactions.create(
            model="gemini-3.5-flash",
            input=prompt,
            store=False,
            timeout=30,
        )
    text = response.output_text
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("Gemini returned an empty response.")
    return text.strip()


def search_topic(topic):
    require_api_key("TAVILY_API_KEY")
    tool = TavilySearchResults(
        max_results=5,
        include_domains=TRUSTED_DOMAINS,
        search_depth="basic",
    )
    results = tool.invoke({"query": topic})
    if not isinstance(results, list):
        raise RuntimeError("Tavily returned no usable search results.")

    evidence = []
    for item in results:
        if not isinstance(item, dict):
            continue
        title = item.get("title")
        url = item.get("url")
        content = item.get("content")
        if not all(isinstance(value, str) and value.strip() for value in (url, content)):
            continue
        evidence.append(
            {
                "title": title.strip() if isinstance(title, str) and title.strip() else "Health information source",
                "url": url.strip(),
                "content": content.strip(),
            }
        )
    if not evidence:
        raise RuntimeError("Tavily returned no usable sources.")
    return evidence


def build_summary(topic, evidence):
    paragraphs = ["Key details from health information sources:"]
    for index, item in enumerate(evidence[:2], start=1):
        excerpt = " ".join(item["content"].split())
        if len(excerpt) > 500:
            excerpt = excerpt[:497].rstrip() + "..."
        paragraphs.append(f"[{index}] {excerpt}")
    paragraphs.append(
        "Search excerpts may omit important context. Open the cited source pages below and "
        "ask a qualified healthcare professional for advice about an individual situation."
    )
    return "\n\n".join(paragraphs)


def build_fallback(topic):
    prompt = (
        "Tavily search did not work, so provide general educational information from model "
        "knowledge only. Write exactly 3-4 short, patient-friendly paragraphs about the topic. "
        "Do not claim the information is current or source-verified. Do not invent citations, "
        "diagnose, prescribe, or give personalized treatment advice. Mention that important "
        "information should be verified with a qualified healthcare professional.\n\n"
        f"Topic: {topic}"
    )
    explanation = call_gemini(prompt)
    return (
        "Gemini fallback: Tavily did not return sources. This general explanation is "
        "generated from model knowledge, has not been verified against live sources, "
        "and is not a diagnosis or treatment plan.\n\n"
        f"{explanation}"
    )


def extract_facts(summary):
    body = summary.split("\n\nSources:", 1)[0]
    has_citations = bool(re.search(r"\[\d+\]", body))
    facts = []
    for paragraph in body.split("\n\n"):
        if paragraph.startswith("Gemini fallback:"):
            continue
        citation_match = re.search(r"\[(\d+)\]", paragraph)
        if has_citations and not citation_match:
            continue
        fact = re.sub(r"\[\d+\]", "", paragraph).strip()
        sentences = re.split(r"(?<=[.!?])\s+", fact)
        citation = citation_match.group(0) if citation_match else ""
        for sentence in sentences:
            sentence = sentence.strip()
            if len(sentence.split()) < 5:
                continue
            if len(sentence) > 280:
                sentence = " ".join(sentence.split()[:35]).rstrip() + "..."
            facts.append((sentence, citation))
    if not facts:
        raise RuntimeError("The summary has no usable fact for a comprehension check.")
    return facts


def extract_fact(summary):
    return extract_facts(summary)[0]


def make_question(topic, summary, quiz_index=0):
    facts = extract_facts(summary)
    answer, citation = facts[quiz_index % len(facts)]
    st.session_state.quiz_index = (quiz_index + 1) % len(facts)
    if citation:
        templates = (
            f"What key detail does source {citation} explain?",
            f"Which information is presented in source {citation}?",
            f"According to source {citation}, what should a reader remember?",
        )
    else:
        templates = (
            f"What is one key point about {topic}?",
            f"Which main idea about {topic} is explained in the summary?",
            f"According to the explanation, what should a reader remember about {topic}?",
        )
    question = templates[quiz_index % len(templates)]
    return question, answer, citation


def grade_answer(expected, answer):
    stop_words = {
        "about", "after", "also", "and", "are", "but", "for", "from", "has", "have",
        "into", "its", "more", "most", "not", "often", "over", "that", "the", "their",
        "them", "there", "these", "they", "this", "those", "through", "with", "when",
        "which", "while", "will", "your",
    }
    expected_terms = set(re.findall(r"[a-z0-9]{3,}", expected.casefold())) - stop_words
    answer_terms = set(re.findall(r"[a-z0-9]{3,}", answer.casefold())) - stop_words
    matched = expected_terms & answer_terms
    coverage = len(matched) / len(expected_terms) if expected_terms else 0.0
    grade = "A" if coverage >= 0.75 else "B" if coverage >= 0.5 else "C" if coverage >= 0.25 else "D" if coverage > 0 else "F"
    feedback = (
        "This learning check is for educational purposes only and does not provide "
        "medical advice or assess clinical understanding."
    )
    return grade, feedback


def reset_session():
    st.session_state.topic = ""
    st.session_state.summary = ""
    st.session_state.sources = []
    st.session_state.mode = ""
    st.session_state.question = ""
    st.session_state.expected = ""
    st.session_state.citation = ""
    st.session_state.quiz_index = 0
    st.session_state.answer = ""
    st.session_state.grade = ""
    st.session_state.feedback = ""
    st.session_state.step = 1
    st.session_state.emergency = False


def main():
    st.set_page_config(
        page_title="HealthBot",
        page_icon="+",
        layout="wide",
        initial_sidebar_state="collapsed",
    )
    if "dark_mode" not in st.session_state:
        st.session_state.dark_mode = False
    ui.inject_styles(st.session_state.dark_mode)
    ui.render_topbar()

    if "step" not in st.session_state:
        reset_session()

    ui.render_hero()
    ui.render_steps(st.session_state.step)

    if st.session_state.step == 1:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown(
            '<div class="panel-title"><span>What would you like to learn?</span><span class="badge blue">General topic</span></div>',
            unsafe_allow_html=True,
        )
        topic = st.text_input(
            "Health topic",
            value=st.session_state.topic,
            placeholder="For example: blood pressure",
            label_visibility="collapsed",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        col1, col2 = st.columns([1, 5])
        with col1:
            learn = st.button("Explore topic", type="primary", use_container_width=True)
        with col2:
            st.caption("Use general topics only. Do not enter names or personal medical details.")

        if learn:
            topic = topic.strip()
            if not topic:
                st.warning("Enter a health topic to continue.")
            elif len(topic) > 1000:
                st.warning("Keep the topic under 1000 characters.")
            else:
                normalized = " ".join(topic.casefold().split())
                if any(phrase in normalized for phrase in RED_FLAG_PHRASES):
                    st.session_state.topic = topic
                    st.session_state.emergency = True
                    st.session_state.step = 4
                    st.rerun()
                else:
                    st.session_state.topic = topic
                    with st.spinner("Finding trusted health information..."):
                        try:
                            evidence = search_topic(topic)
                            summary = build_summary(topic, evidence)
                            mode = "tavily"
                        except Exception:
                            evidence = []
                            try:
                                summary = build_fallback(topic)
                                mode = "gemini_fallback"
                            except Exception as error:
                                st.error(f"Tavily and Gemini were unavailable. {error}")
                                st.stop()
                    st.session_state.summary = summary
                    st.session_state.sources = evidence
                    st.session_state.mode = mode
                    st.session_state.step = 2
                    st.rerun()

    elif st.session_state.step == 2:
        ui.render_summary(st.session_state.summary, st.session_state.mode)
        if st.session_state.sources:
            ui.render_sources(st.session_state.sources)

        col1, col2 = st.columns([1, 5])
        with col1:
            ready = st.button("Start check", type="primary", use_container_width=True)
        with col2:
            if st.button("Change topic", use_container_width=True):
                reset_session()
                st.rerun()

        if ready:
            question, expected, citation = make_question(
                st.session_state.topic,
                st.session_state.summary,
                st.session_state.get("quiz_index", 0),
            )
            st.session_state.question = question
            st.session_state.expected = expected
            st.session_state.citation = citation
            st.session_state.step = 3
            st.rerun()

    elif st.session_state.step == 3:
        ui.render_question(st.session_state.question)
        answer = st.text_area(
            "Your answer",
            value=st.session_state.answer,
            height=140,
            placeholder="Write your answer in a few words or sentences...",
        )
        col1, col2 = st.columns([1, 5])
        with col1:
            submit = st.button("Submit answer", type="primary", use_container_width=True)
        with col2:
            if st.button("Back to summary", use_container_width=True):
                st.session_state.step = 2
                st.rerun()

        if submit:
            st.session_state.answer = answer.strip()
            grade, feedback = grade_answer(
                st.session_state.expected,
                st.session_state.answer,
            )
            st.session_state.grade = grade
            st.session_state.feedback = feedback
            st.session_state.step = 5
            st.rerun()

    elif st.session_state.step == 4:
        ui.render_emergency()
        if st.button("Start with another topic", type="primary"):
            reset_session()
            st.rerun()

    elif st.session_state.step == 5:
        ui.render_grade(st.session_state.grade, st.session_state.feedback)
        col1, col2 = st.columns([1, 5])
        with col1:
            if st.button("Learn another topic", type="primary", use_container_width=True):
                reset_session()
                st.rerun()
        with col2:
            st.caption(f"Topic: {st.session_state.topic}")

    ui.render_footer()


if __name__ == "__main__":
    main()
