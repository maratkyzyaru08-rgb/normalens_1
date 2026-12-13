







import json
import urllib.error
import urllib.request
import streamlit as st
import pandas as pd

from photo_analysis import photo_section

st.set_page_config(
    page_title="NormaLens — ҚР Құрылыс Нормалары",
    page_icon="📐",
    layout="wide",
)



# NormaLens — ерекше архитектуралық интерфейс (Graphite / Champagne Gold)
st.markdown("""
<style>
:root {
    --nl-gold: #d9b487;
    --nl-cream: #f2e6d5;
    --nl-bg: #15171b;
    --nl-panel: #22252b;
    --nl-muted: #b8b0a6;
}

/* Бет фоны және негізгі өлшем */
.stApp {
    background:
      radial-gradient(ellipse at 85% 5%, rgba(196,151,97,.18), transparent 32%),
      radial-gradient(ellipse at 5% 45%, rgba(91,111,130,.12), transparent 30%),
      linear-gradient(145deg, #14161a 0%, #202127 52%, #17191d 100%);
    color: var(--nl-cream);
}
.block-container { max-width: 1320px; padding-top: 1.8rem; padding-bottom: 3rem; }

/* Қаріптер мен тақырыптар */
h1, h2, h3 {
    color: var(--nl-cream) !important;
    letter-spacing: -.035em;
}
h1 { font-size: clamp(2rem, 4vw, 3.15rem) !important; }
h2, h3 { color: var(--nl-gold) !important; }

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #121418, #28262a);
    border-right: 1px solid rgba(217,180,135,.28);
}
section[data-testid="stSidebar"] * { color: #eee2d2; }

/* Контент блоктары мен карточкалар */
div[data-testid="stVerticalBlockBorderWrapper"],
div[data-testid="stExpander"] {
    background: linear-gradient(145deg, rgba(255,255,255,.075), rgba(255,255,255,.025));
    border: 1px solid rgba(217,180,135,.23);
    border-radius: 18px;
}
div[data-testid="stMetric"] {
    background: linear-gradient(135deg, #292b31, #373139);
    border: 1px solid rgba(217,180,135,.25);
    border-radius: 18px;
    padding: 18px 20px;
}
div[data-testid="stMetricLabel"] { color: #c8b8a4 !important; }
div[data-testid="stMetricValue"] { color: var(--nl-gold) !important; }

/* Енгізу өрістері */
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    background: #292c32 !important;
    color: #f5eee5 !important;
    border: 1px solid #615344 !important;
    border-radius: 12px !important;
}
div[data-baseweb="select"] > div {
    background: #292c32 !important;
    border-color: #615344 !important;
    border-radius: 12px !important;
}
label, .stMarkdown p { color: #e6ddd1; }

/* Батырмалар */
.stButton > button, .stDownloadButton > button {
    border: 1px solid rgba(232,198,157,.45);
    border-radius: 12px;
    background: linear-gradient(120deg, #c7a078, #ead0ad);
    color: #191a1d !important;
    font-weight: 700;
    min-height: 45px;
    transition: transform .18s ease, box-shadow .18s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(217,180,135,.2);
    border-color: #f1d7b4;
Бұл сөйлесу ұзарған сайын, ChatGPT чатта бұған дейін айтылған мәліметтерді ұмытып қалуы мүмкін. Әр сөйлесудегі контекст көлемін арттыру үшін жоғары тарифке өтіңіз.



