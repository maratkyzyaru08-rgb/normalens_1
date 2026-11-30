import json
import urllib.error
import urllib.request
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="NormaLens — ҚР Құрылыс Нормалары",
    page_icon="📐",
    layout="wide",
)

NORMS_DATA = [
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Баспалдақ маршының ені (м)",
        "min": 1.05,
        "max": 10.0,
        "clause": "ҚР ҚН 3.02-01-2018, 4.4.12-тармақ",
        "desc": "Екі қабатты және одан биік тұрғын үйлердегі баспалдақ маршының ені кемінде 1,05 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Жалпы дәліз ені (м)",
        "min": 1.40,
        "max": 10.0,
        "clause": "ҚР ҚН 3.02-01-2018, 4.4.15-тармақ",
        "desc": "Ұзындығы 40 м-ге дейінгі пәтераралық дәліздің ені кемінде 1,4 м, 40 м-ден асса — 1,6 м болуы керек.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Эвакуациялық есік ені (м)",
        "min": 0.80,
        "max": 5.0,
        "clause": "ҚР ҚН 2.02-01-2023, 5.2.14-тармақ",
        "desc": "Эвакуациялық шығу есіктерінің жарықтағы ені кемінде 0,8 м, биіктігі кемінде 1,9 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Терезе/еден ауданы қатынасы (1:X)",
        "min": 5.5,
        "max": 8.0,
        "clause": "ҚР ҚН 3.02-01-2018, 9.12-тармақ",
        "desc": "Тұрғын бөлмелер мен асүйлердегі терезе ойықтарының ауданы еден ауданына қатынасы 1:5,5-тен 1:8-ге дейін болуы керек.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Тұрғын бөлме биіктігі (м)",
        "min": 2.50,
        "max": 4.50,
        "clause": "ҚР ҚН 3.02-01-2018, 5.1.6-тармақ",
        "desc": "Көп пәтерлі тұрғын үйлердегі пәтер бөлмелерінің еденнен төбеге дейінгі биіктігі кемінде 2,5 м болуы керек.",
    },
    {
        "object": "Қоғамдық ғимарат",
        "param": "Баспалдақ маршының ені (м)",
        "min": 1.35,
        "max": 10.0,
        "clause": "ҚР ҚН 3.02-07-2013, 5.18-тармақ",
        "desc": "Қоғамдық ғимараттардағы негізгі эвакуациялық баспалдақ маршының ені кемінде 1,35 м болуы тиіс.",
    },
    {
        "object": "Қоғамдық ғимарат",
        "param": "Жалпы дәліз ені (м)",
        "min": 1.80,
        "max": 15.0,
        "clause": "ҚР ҚН 2.02-01-2023, 5.3.4-тармақ",
        "desc": "Қоғамдық ғимараттардағы негізгі дәліздердің ені 50-ден астам адам эвакуацияланғанда кемінде 1,8 м болуы керек.",
    },
    {
        "object": "Қоғамдық ғимарат",
        "param": "Эвакуациялық есік ені (м)",
        "min": 1.20,
        "max": 5.0,
        "clause": "ҚР ҚН 2.02-01-2023, 5.2.15-тармақ",
        "desc": "50-ден астам адам болатын бөлмелерден шығатын эвакуация есігінің ені кемінде 1,2 м болуы тиіс.",
    },
    {
        "object": "Қоғамдық ғимарат",
        "param": "Терезе/еден ауданы қатынасы (1:X)",
        "min": 4.0,
        "max": 6.0,
        "clause": "ҚР ҚН 2.04-01-2017, 6.4-тармақ",
        "desc": "Оқу және жұмыс бөлмелерінде табиғи жарықтандыру үшін терезе/еден қатынасы 1:4 – 1:6 аралығында болуы керек.",
    },
    {
        "object": "Қоғамдық ғимарат",
        "param": "Пандус көлбеулігі (%)",
        "min": 5.0,
        "max": 8.0,
        "clause": "ҚР ҚН 3.06-01-2023, 5.1.12-тармақ",
        "desc": "Халықтың аз қозғалатын топтарына арналған пандустардың бойлық көлбеулігі 8%-дан аспауы тиіс.",
    },
]
df_norms = pd.DataFrame(NORMS_DATA)


def build_fallback_explanation(check_results: list) -> str:
    lines = [
        "(Ескерту: Groq сервисіне уақытша қолжетімсіздік немесе кілт болмағандықтан, білім базасындағы ҚР нормалары бойынша автоматты сараптама шығарылды.)"
    ]
    for r in check_results:
        param = r["Параметр"]
        val = r["Енгізілген мән"]
        clause = r["Тармақ"]
        desc = r["Талап"]
        if "Сәйкес" in r["Нәтиже"] and "емес" not in r["Нәтиже"]:
            lines.append(f"- {param} ({val}): {clause} талабына сәйкес. {desc}")
        else:
            lines.append(
                f"- {param} ({val}): {clause} талабына сәйкес емес. {desc} "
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
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "gemma2-9b-it",
        "meta-llama/llama-4-scout-17b-16e-instruct",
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
    return "llama-3.1-8b-instant"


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
    with urllib.request.urlopen(req, timeout=20) as resp:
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


st.title("📐 NormaLens — ҚР Құрылыс Нормаларын Тексеру")
st.caption("Сәулет студенттерінің курстық жобаларына арналған ЖИ-көмекші")

with st.sidebar:
    st.header("📚 Нормалар білім базасы")
    st.dataframe(df_norms[["object", "param", "clause"]], hide_index=True, use_container_width=True)

obj_type = st.selectbox("1. Нысан түрін таңдаңыз:", df_norms["object"].unique())
filtered_norms = df_norms[df_norms["object"] == obj_type].reset_index(drop=True)

st.subheader("2. Жобалық өлшемдерді енгізіңіз:")
cols = st.columns(2)
user_inputs = {}
for idx, row in filtered_norms.iterrows():
    with cols[idx % 2]:
        default_val = round((row["min"] + min(row["max"], row["min"] + 0.5)) / 2, 2)
        user_inputs[row["param"]] = st.number_input(
            row["param"],
            min_value=0.05,
            max_value=100.0,
            value=float(default_val),
            step=0.05,
        )

if st.button("🔍 Нормамен тексеру", type="primary"):
    results = []
    for _, row in filtered_norms.iterrows():
        val = user_inputs[row["param"]]
        is_ok = row["min"] <= val <= row["max"]
        results.append({
            "Параметр": row["param"],
            "Енгізілген мән": val,
            "Норма шегі": f"{row['min']} – {row['max']}",
            "Нәтиже": "✅ Сәйкес" if is_ok else "❌ Сәйкес емес",
            "Тармақ": row["clause"],
            "Талап": row["desc"],
        })

    res_df = pd.DataFrame(results)
    st.subheader("3. Тексеру нәтижесі:")
    st.table(res_df[["Параметр", "Енгізілген мән", "Норма шегі", "Нәтиже", "Тармақ"]])

    st.subheader("4. ЖИ-сарапшының түсіндірмесі және ұсынысы:")
    kb_text = "\n".join(
        [f"- {r['clause']}: {r['desc']} (Шек: {r['min']}–{r['max']})" for _, r in filtered_norms.iterrows()]
    )
    check_text = "\n".join(
        [f"- {r['Параметр']}: енгізілді {r['Енгізілген мән']}, нәтиже: {r['Нәтиже']} ({r['Тармақ']})" for r in results]
    )

    prompt = f"""БІЛІМ БАЗАСЫ:
{kb_text}

ТЕКСЕРУ НӘТИЖЕСІ:
{check_text}

Жоғарыдағы білім базасы мен тексеру нәтижесіне сүйеніп, әр параметр бойынша тармақты атай отырып қысқа түсіндірме бер. «Сәйкес емес» параметрлерге нақты сәулеттік түзету ұсын."""

    ai_text, is_live_ai = generate_ai_explanation(prompt, results)
    if is_live_ai:
        st.info(ai_text)
    else:
        st.markdown(ai_text)
  
