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

BANNER_IMAGE_URL = (
    "https://raw.githubusercontent.com/maratkyzyaru08-rgb/normalens_1/main/banner2.jpg"
)

MKD = "Көп пәтерлі тұрғын үй"
PUB = "Қоғамдық ғимарат"
SP = "СП РК 3.02-101-2012, "

NORMS_DATA = [
    {"object": MKD, "param": "Баспалдақ маршының ені (м)", "min": 1.05, "max": 10.0,
     "clause": SP + "4.4.3.6-тармақ, 6-кесте",
     "desc": "Секциялық тұрғын үйлердегі тұрғын қабаттарға апаратын баспалдақ маршының ені кемінде 1,05 м (дәліздік үйде — кемінде 1,2 м) болуы тиіс."},
    {"object": MKD, "param": "Баспалдақ маршының еңісі (1:X)", "min": 1.25, "max": 1.75,
     "clause": SP + "4.4.3.6-тармақ, 6-кесте",
     "desc": "3 қабат және одан жоғары секциялық және дәліздік үйлердің баспалдақ еңісі 1:1,75-тен тік болмауы тиіс (2 қабатты секциялық үйде — 1:1,5-ке дейін)."},
    {"object": MKD, "param": "Жалпы дәліз ені (м)", "min": 1.20, "max": 10.0,
     "clause": SP + "4.2.21-тармақ",
     "desc": "Ортақ дәліздердің ені кемінде 1,2 м; дәліздік үйде ұзындығы 40 м-ге дейін — кемінде 1,4 м, 40 м-ден асса — кемінде 1,6 м болуы керек."},
    {"object": MKD, "param": "Эвакуация жолының биіктігі (м)", "min": 2.00, "max": 10.0,
     "clause": SP + "4.2.20-тармақ",
     "desc": "Ғимараттағы эвакуациялық жолдардың биіктігі спринклер жүйесін ескере отырып, кемінде 2,0 м болуы тиіс."},
    {"object": MKD, "param": "Пәтерден баспалдақ-лифт торабына қашықтық (м)", "min": 0.05, "max": 40.0,
     "clause": SP + "4.2.32-тармақ",
     "desc": "Дәліздік және галереялық үйлерде пәтер есігінен баспалдақ-лифт торабына дейінгі қашықтық 40 м-ден аспауы тиіс."},
    {"object": MKD, "param": "Терезе/еден ауданы қатынасы (1:X)", "min": 5.5, "max": 8.0,
     "clause": SP + "4.4.4.15, 4.4.10.12-тармақтар",
     "desc": "Тұрғын бөлмелер мен асүйлердегі жарық ойықтары ауданының еден ауданына қатынасы 1:5,5-тен артық емес және 1:8-ден кем болмауы тиіс."},
    {"object": MKD, "param": "Тұрғын үй-жайдың төбе биіктігі (м)", "min": 2.50, "max": 3.50,
     "clause": SP + "4.1.2-тармақ, 1-кесте",
     "desc": "Тұрғын үй-жайлардың еденнен төбеге дейінгі биіктігі: III класс — кемінде 2,5 м, II класс — кемінде 2,7 м (құрастырмалы — 2,6 м), I класс — 3,0 м және одан жоғары."},
    {"object": MKD, "param": "Пәтер ішіндегі дәліз/холл биіктігі (м)", "min": 2.10, "max": 5.0,
     "clause": SP + "4.4.4.25-тармақ",
     "desc": "Пәтер ішіндегі дәліздер мен холлдардың биіктігі адамдардың қауіпсіз жүріп-тұруы үшін кемінде 2,1 м болуы тиіс."},
    {"object": MKD, "param": "Ортақ бөлме (қонақ бөлме) ені (м)", "min": 3.00, "max": 15.0,
     "clause": SP + "4.4.4.10-тармақ",
     "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде ортақ бөлменің (қонақ бөлменің) ені кемінде 3,0 м болуы тиіс."},
    {"object": MKD, "param": "Жатын бөлме ені (м)", "min": 2.40, "max": 15.0,
     "clause": SP + "4.4.4.10-тармақ",
     "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде жатын бөлменің ені кемінде 2,4 м болуы тиіс."},
    {"object": MKD, "param": "Жатын бөлме ауданы (м²)", "min": 10.0, "max": 80.0,
     "clause": SP + "4.4.4.17-тармақ",
     "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде жатын бөлме ауданы кемінде 10 м² болуы тиіс."},
    {"object": MKD, "param": "Кіреберіс тамбурының өлшемі (м)", "min": 1.65, "max": 10.0,
     "clause": SP + "4.4.2.12, 4.4.10.6-тармақтар",
     "desc": "Тұрғын үйдің негізгі кіреберісіндегі тамбур өлшемі климаттық ауданға қарай кемінде 1,65 м × 1,65 м болуы тиіс."},
    {"object": MKD, "param": "Пәтерден қоқыс клапанына қашықтық (м)", "min": 0.05, "max": 25.0,
     "clause": SP + "4.7.5.4-тармақ",
     "desc": "Пәтер есігінен ең жақын қоқыс құбырының жүктеу клапанына дейінгі қашықтық 25 м-ден аспауы тиіс."},
    {"object": MKD, "param": "МШТ қозғалыс жолының ені (м)", "min": 1.50, "max": 10.0,
     "clause": SP + "4.6.4-тармақ",
     "desc": "Мүмкіндігі шектеулі жандардың кресло-арбамен қозғалу жолының таза ені бір бағытта кемінде 1,5 м (қарсы қозғалыста — 1,8 м) болуы тиіс."},
    {"object": MKD, "param": "МШТ есік/ойық жарықтағы ені (м)", "min": 0.90, "max": 5.0,
     "clause": SP + "4.6.11-тармақ",
     "desc": "МШТ үшін бөлмелер мен дәліздерден баспалдақ торына шығатын есік және ашық ойықтардың жарықтағы ені кемінде 0,9 м болуы тиіс."},
    {"object": MKD, "param": "МШТ табалдырық биіктігі (м)", "min": 0.0, "max": 0.014,
     "clause": SP + "4.6.6-тармақ",
     "desc": "Есік ойықтарында, әдетте, табалдырық болмауы керек; қажет болғанда табалдырық биіктігі 0,014 м-ден аспауы тиіс."},
    {"object": PUB, "param": "Баспалдақ маршының ені (м)", "min": 1.35, "max": 10.0,
     "clause": "ҚР ҚН 3.02-07-2013, 5.18-тармақ",
     "desc": "Қоғамдық ғимараттардағы негізгі эвакуациялық баспалдақ маршының ені кемінде 1,35 м болуы тиіс."},
    {"object": PUB, "param": "Жалпы дәліз ені (м)", "min": 1.80, "max": 15.0,
     "clause": "ҚР ҚН 2.02-01-2023, 5.3.4-тармақ",
     "desc": "Қоғамдық ғимараттардағы негізгі дәліздердің ені 50-ден астам адам эвакуацияланғанда кемінде 1,8 м болуы керек."},
    {"object": PUB, "param": "Эвакуациялық есік ені (м)", "min": 1.20, "max": 5.0,
     "clause": "ҚР ҚН 2.02-01-2023, 5.2.15-тармақ",
     "desc": "50-ден астам адам болатын бөлмелерден шығатын эвакуация есігінің ені кемінде 1,2 м болуы тиіс."},
    {"object": PUB, "param": "Терезе/еден ауданы қатынасы (1:X)", "min": 4.0, "max": 6.0,
     "clause": "ҚР ҚН 2.04-01-2017, 6.4-тармақ",
     "desc": "Оқу және жұмыс бөлмелерінде табиғи жарықтандыру үшін терезе/еден қатынасы 1:4 – 1:6 аралығында болуы керек."},
    {"object": PUB, "param": "Пандус көлбеулігі (%)", "min": 5.0, "max": 8.0,
     "clause": "ҚР ҚН 3.06-01-2023, 5.1.12-тармақ",
     "desc": "Халықтың аз қозғалатын топтарына арналған пандустардың бойлық көлбеулігі 8%-дан аспауы тиіс."},
]
df_norms = pd.DataFrame(NORMS_DATA)


def inject_arch_theme() -> None:
    st.markdown(
        """
        <style>
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

            html, body, [class*="css"] {
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            }

            .stApp {
                background-color: #EAE3D9;
                color: #1F1B18;
            }

            header[data-testid="stHeader"] {
                background-color: rgba(234, 227, 217, 0.85);
            }

            /* Бүйірлік панель */
            section[data-testid="stSidebar"] {
                background-color: #2B2623;
                border-right: 1px solid #3D3631;
            }
            section[data-testid="stSidebar"] * {
                color: #F3EEE7;
            }
            section[data-testid="stSidebar"] div[role="radiogroup"] label {
                background-color: #362F2B;
                border: 1px solid #4A403A;
                border-radius: 10px;
                padding: 0.45rem 0.75rem;
                margin-bottom: 0.35rem;
                width: 100%;
                cursor: pointer;
            }

            /* Сәулеттік Hero баннер */
            .normalens-hero {
                position: relative;
                min-height: 270px;
                display: flex;
                align-items: center;
                border-radius: 24px;
                margin-bottom: 1.5rem;
                overflow: hidden;
                background-color: #171411;
                box-shadow: 0 12px 28px rgba(31, 27, 24, 0.14);
            }
           .normalens-hero-img {
                position: absolute;
                top: 0;
                left: 0;
                width: 100%;
                height: 100%;
                object-fit: cover;
                object-position: right center;
                -webkit-mask-image: linear-gradient(
                    90deg,
                    rgba(0, 0, 0, 0) 0%,
                    rgba(0, 0, 0, 0) 24%,
                    rgba(0, 0, 0, 0.15) 32%,
                    rgba(0, 0, 0, 0.45) 40%,
                    rgba(0, 0, 0, 0.78) 48%,
                    rgba(0, 0, 0, 1) 58%,
                    rgba(0, 0, 0, 1) 100%
                );
                mask-image: linear-gradient(
                    90deg,
                    rgba(0, 0, 0, 0) 0%,
                    rgba(0, 0, 0, 0) 24%,
                    rgba(0, 0, 0, 0.15) 32%,
                    rgba(0, 0, 0, 0.45) 40%,
                    rgba(0, 0, 0, 0.78) 48%,
                    rgba(0, 0, 0, 1) 58%,
                    rgba(0, 0, 0, 1) 100%
                );
                z-index: 1;
            }
            .normalens-hero-fade {
                position: absolute;
                inset: 0;
                background: linear-gradient(
                    90deg,
                    #171411 0%,
                    #171411 26%,
                    rgba(23, 20, 17, 0.72) 38%,
                    rgba(23, 20, 17, 0.28) 50%,
                    rgba(23, 20, 17, 0.0) 62%
                );
                z-index: 2;
            }
            .normalens-hero-content {
                position: relative;
                z-index: 3;
                padding: 2.2rem 2.8rem;
                max-width: 470px;
            }
            .normalens-hero-title {
                font-size: 3.1rem;
                font-weight: 800;
                line-height: 1.08;
                letter-spacing: -0.025em;
                color: #FFFFFF;
                margin: 0 0 0.9rem 0;
            }
            .normalens-hero-title span {
                color: #E2B07A;
            }
            .normalens-hero-sub {
                font-size: 1.35rem;
                font-weight: 400;
                line-height: 1.35;
                color: #F4EFE8;
                margin: 0;
            }

            h1, h2, h3 {
                color: #1F1B18;
                letter-spacing: -0.015em;
            }

            div[data-baseweb="select"] > div,
            div[data-baseweb="input"] > div,
            div[data-testid="stFileUploaderDropzone"] {
                background-color: #FAF8F5 !important;
                border-radius: 12px !important;
                border: 1px solid #D7CEC2 !important;
                color: #1F1B18 !important;
            }
            div[data-testid="stFileUploaderDropzone"] {
                padding: 1.1rem 1.25rem !important;
            }

            .stButton > button,
            .stDownloadButton > button {
                background-color: #826143 !important;
                color: #FFFFFF !important;
                border: none !important;
                border-radius: 999px !important;
                padding: 0.62rem 1.9rem !important;
                font-weight: 600 !important;
                transition: background-color 0.2s ease, transform 0.15s ease;
            }
            .stButton > button:hover,
            .stDownloadButton > button:hover {
                background-color: #694D33 !important;
                color: #FFFFFF !important;
                transform: translateY(-1px);
            }

            div[data-testid="stTable"] table,
            div[data-testid="stDataFrame"] {
                background-color: #FAF8F5;
                border-radius: 14px;
                overflow: hidden;
                border: 1px solid #D7CEC2;
            }
            div[data-testid="stStatusWidget"] {
                background-color: #FAF8F5;
                border: 1px solid #D7CEC2;
                border-radius: 14px;
            }

            hr {
                border-color: #D7CEC2;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


inject_arch_theme()


def _extract_unit(param_label: str) -> str:
    if "(" in param_label and ")" in param_label:
        return param_label.split("(", 1)[1].rsplit(")", 1)[0].strip()
    return ""


def build_fallback_explanation(check_results: list) -> str:
    lines = [
        "(Ескерту: Groq сервисіне уақытша қолжетімсіздік немесе кілт болмағандықтан, білім базасындағы ҚР нормалары бойынша автоматты сараптама шығарылды.)"
    ]
    for r in check_results:
        param = r["Параметр"]
        val = r["Енгізілген мән"]
        unit = r.get("Бірлік", "")
        val_str = f"{val} {unit}".strip()
        clause = r["Тармақ"]
        desc = r["Талап"]
        if "Сәйкес" in r["Нәтиже"] and "емес" not in r["Нәтиже"]:
            lines.append(f"- {param} ({val_str}): {clause} талабына сәйкес. {desc}")
        else:
            lines.append(
                f"- {param} ({val_str}): {clause} талабына сәйкес емес. {desc} "
                f"Ұсыныс: жобалық өлшемді көрсетілген норма шегіне дейін реттеп, сызбаны қайта тексеріңіз."
            )
    return "\n".join(lines)


def _fetch_groq_models(api_key: str) -> list[str]:
    req = urllib.request.Request(
        "https://api.groq.com/openai/v1/models",
        headers={
            "Authorization": f"Bearer {api_key}",
            "User-Agent": "NormaLens-Streamlit/1.0",
        },
        method="GET",
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        items = data.get("data") or []
        return [m.get("id") for m in items if isinstance(m, dict) and m.get("id")]


def _choose_groq_model(api_key: str) -> str:
    preferred = [
        "openai/gpt-oss-120b",
        "openai/gpt-oss-20b",
        "qwen/qwen3.8-27b",
    ]
    try:
        available = _fetch_groq_models(api_key)
        for p in preferred:
            if p in available:
                return p
        for m in available:
            low = m.lower()
            if "whisper" not in low and "guard" not in low and "tts" not in low:
                return m
    except Exception:
        pass
    return "openai/gpt-oss-20b"


def call_groq(prompt_text: str, api_key: str) -> str | None:
    model_name = _choose_groq_model(api_key)
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": model_name,
        "messages": [
            {
                "role": "system",
                "content": (
                    "Сен — Қазақстан Республикасының құрылыс нормалары бойынша сәулет "
                    "студенттеріне көмектесетін сарапшысың. Тек берілген білім базасына "
                    "сүйен, ойдан норма шығарма, әр параметр бойынша тармақты көрсетіп, "
                    "қазақ тілінде қысқа әрі нақты түсіндірме мен сәулеттік ұсыныс бер."
                ),
            },
            {"role": "user", "content": prompt_text},
        ],
        "temperature": 0.25,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "NormaLens-Streamlit/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices:
            msg = (choices[0].get("message") or {}).get("content")
            if msg:
                return msg.strip()
    return None


def generate_ai_explanation(prompt_text: str, check_results: list) -> tuple[str, bool]:
    api_key = st.secrets.get("GROQ_API_KEY")
    if not api_key:
        return build_fallback_explanation(check_results), False

    try:
        answer = call_groq(prompt_text, api_key)
        if answer:
            return answer, True
    except urllib.error.HTTPError as err:
        body = ""
        try:
            body = err.read().decode("utf-8", errors="replace")
        except Exception:
            pass
        st.caption(f"DEBUG [Groq HTTP {err.code}]: {body[:220]}")
    except Exception as err:
        st.caption(f"DEBUG [Groq]: {err}")

    return build_fallback_explanation(check_results), False


if "last_check" not in st.session_state:
    st.session_state["last_check"] = None

img_tag = (
    f'<img class="normalens-hero-img" src="{BANNER_IMAGE_URL}" alt="Сәулеттік ғимарат" />'
    if BANNER_IMAGE_URL
    else ""
)

st.markdown(
    f"""
    <div class="normalens-hero">
        {img_tag}
        <div class="normalens-hero-fade"></div>
        <div class="normalens-hero-content">
            <div class="normalens-hero-title">Norma<span>Lens</span></div>
            <p class="normalens-hero-sub">
                ҚР құрылыс нормаларына сәйкес жобаларыңызды тексеріңіз
            </p>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.markdown("## NormaLens")
    st.caption("ҚР Құрылыс Нормалары")
    mode = st.radio(
        "Бөлімді таңдаңыз:",
        ["Қолмен енгізу", "Фото арқылы", "Нормалар"],
        key="nav_mode",
    )

if mode == "Фото арқылы":
    photo_section(NORMS_DATA)

elif mode == "Нормалар":
    st.subheader("📚 ҚР Құрылыс Нормалары Кестесі")
    st.caption(
        "Базада СП РК 3.02-101-2012, ҚР ҚН 3.02-01-2018, 2.02-01-2023, "
        "3.02-07-2013, 2.04-01-2017 және 3.06-01-2023 талаптары қамтылған."
    )
    filter_obj = st.selectbox(
        "Нысан түрі бойынша сүзгі:",
        ["Барлығы"] + list(df_norms["object"].unique()),
        key="norms_filter_obj",
    )
    table_df = (
        df_norms
        if filter_obj == "Барлығы"
        else df_norms[df_norms["object"] == filter_obj]
    ).copy()
    table_df = table_df.reset_index(drop=True)
    table_df["Норма шегі"] = table_df.apply(
        lambda r: f"{r['min']} – {r['max']}", axis=1
    )
    display_norms = table_df[["object", "param", "Норма шегі", "clause", "desc"]].rename(
        columns={
            "object": "Нысан түрі",
            "param": "Параметр",
            "clause": "Нормативтік тармақ",
            "desc": "Талап сипаттамасы",
        }
    )
    st.dataframe(display_norms, hide_index=True, use_container_width=True)

else:  # "Қолмен енгізу"
    obj_type = st.selectbox("1. Нысан түрін таңдаңыз:", df_norms["object"].unique())
    filtered_norms = df_norms[df_norms["object"] == obj_type].reset_index(drop=True)

    st.subheader("2. Жобалық өлшемдерді енгізіңіз:")
    st.caption("Өлшем бірлігі әр өрістің атауында көрсетілген: метр (м), шаршы метр (м²), пайыз (%) немесе қатынас саны (1:X).")

    cols = st.columns(2)
    user_inputs = {}
    for idx, row in filtered_norms.iterrows():
        unit = _extract_unit(row["param"])
        unit_note = f"Бірлігі: {unit}" if unit else "Сандық мән"
        safe_min = max(0.0, float(row["min"]))
        safe_max = max(safe_min + 0.05, float(row["max"]))
        step_val = 0.002 if safe_max <= 0.1 else (0.01 if safe_max < 1.0 else 0.05)
        with cols[idx % 2]:
            default_val = round((safe_min + min(safe_max, safe_min + step_val * 4)) / 2, 3)
            user_inputs[row["param"]] = st.number_input(
                label=row["param"],
                min_value=0.0,
                max_value=100.0,
                value=float(default_val),
                step=float(step_val),
                format="%.3f" if step_val == 0.002 else "%.2f",
                help=f"{unit_note} · Норма шегі: {row['min']} – {row['max']} ({row['clause']})",
                key=f"input_{obj_type}_{idx}_{row['param']}",
            )

    if st.button("🔍 Нормамен тексеру", type="primary"):
        prev_snapshot = st.session_state.get("last_check")
        prev_by_param = {}
        if prev_snapshot and prev_snapshot.get("object") == obj_type:
            prev_by_param = {item["Параметр"]: item for item in prev_snapshot.get("results", [])}

        with st.status("Тексеру және ЖИ талдауы орындалуда...", expanded=True) as status_box:
            st.write("1/2: Енгізілген өлшемдер ҚР ҚН шектерімен салыстырылуда...")
            results = []
            changed_notes = []

            for _, row in filtered_norms.iterrows():
                param_name = row["param"]
                unit = _extract_unit(param_name)
                val = user_inputs[param_name]
                is_ok = (row["min"] - 1e-9) <= val <= (row["max"] + 1e-9)
                status = "✅ Сәйкес" if is_ok else "❌ Сәйкес емес"

                prev_item = prev_by_param.get(param_name)
                if prev_item is not None:
                    prev_val = prev_item["Енгізілген мән"]
                    prev_status = prev_item["Нәтиже"]
                    prev_display = f"{prev_val} {unit} ({prev_status})".strip()
                    if prev_val != val or prev_status != status:
                        changed_notes.append(
                            f"**{param_name}**: `{prev_val} {unit}` ({prev_status}) → **`{val} {unit}`** ({status})"
                        )
                else:
                    prev_display = "—"

                results.append({
                    "Параметр": param_name,
                    "Бірлік": unit,
                    "Енгізілген мән": val,
                    "Мән (бірлігімен)": f"{val} {unit}".strip(),
                    "Норма шегі": f"{row['min']} – {row['max']} {unit}".strip(),
                    "Алдыңғы нәтиже": prev_display,
                    "Нәтиже": status,
                    "Тармақ": row["clause"],
                    "Талап": row["desc"],
                })

            st.session_state["last_check"] = {
                "object": obj_type,
                "results": results,
            }

            st.write("2/2: ЖИ-сарапшы түсіндірмесі мен сәулеттік ұсынысы дайындалуда...")
            kb_text = "\n".join(
                [f"- {r['clause']}: {r['desc']} (Шек: {r['min']}–{r['max']})" for _, r in filtered_norms.iterrows()]
            )
            check_text = "\n".join(
                [
                    f"- {r['Параметр']}: енгізілді {r['Мән (бірлігімен)']}, нәтиже: {r['Нәтиже']} ({r['Тармақ']})"
                    for r in results
                ]
            )
            prompt = f"""БІЛІМ БАЗАСЫ:
{kb_text}

ТЕКСЕРУ НӘТИЖЕСІ:
{check_text}

Жоғарыдағы білім базасы мен тексеру нәтижесіне сүйеніп, әр параметр бойынша тармақты атай отырып қысқа түсіндірме бер. «Сәйкес емес» параметрлерге нақты сәулеттік түзету ұсын."""

            ai_text, is_live_ai = generate_ai_explanation(prompt, results)
            status_box.update(
                label="Тексеру және ЖИ түсіндірмесі аяқталды!",
                state="complete",
                expanded=False,
            )

        if prev_by_param:
            if changed_notes:
                st.success(
                    "🔄 Қайта тексеруде жаңарған параметрлер:\n\n"
                    + "\n\n".join(f"- {note}" for note in changed_notes)
                )
            else:
                st.info("🔄 Қайта тексеру орындалды — мәндер мен мәртебелер алдыңғы тексеруден өзгерген жоқ.")

        res_df = pd.DataFrame(results)
        st.subheader("3. Тексеру нәтижесі:")
        st.table(
            res_df[[
                "Параметр",
                "Мән (бірлігімен)",
                "Норма шегі",
                "Алдыңғы нәтиже",
                "Нәтиже",
                "Тармақ",
            ]]
        )

        st.subheader("4. ЖИ-сарапшының түсіндірмесі және ұсынысы:")
        if is_live_ai:
            st.info(ai_text)
        else:
            st.markdown(ai_text)
