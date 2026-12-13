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
        "clause": "СП РК 3.02-101-2012, 4.4.3.6-тармақ, 6-кесте",
        "desc": "Секциялық тұрғын үйлердегі тұрғын қабаттарға апаратын баспалдақ маршының ені кемінде 1,05 м (дәліздік үйде — кемінде 1,2 м) болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Баспалдақ маршының еңісі (1:X)",
        "min": 1.25,
        "max": 1.75,
        "clause": "СП РК 3.02-101-2012, 4.4.3.6-тармақ, 6-кесте",
        "desc": "3 қабат және одан жоғары секциялық және дәліздік үйлердің баспалдақ еңісі 1:1,75-тен тік болмауы тиіс (2 қабатты секциялық үйде — 1:1,5-ке дейін).",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Жалпы дәліз ені (м)",
        "min": 1.20,
        "max": 10.0,
        "clause": "СП РК 3.02-101-2012, 4.2.21-тармақ",
        "desc": "Ортақ дәліздердің ені кемінде 1,2 м; дәліздік үйде ұзындығы 40 м-ге дейін — кемінде 1,4 м, 40 м-ден асса — кемінде 1,6 м болуы керек.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Эвакуация жолының биіктігі (м)",
        "min": 2.00,
        "max": 10.0,
        "clause": "СП РК 3.02-101-2012, 4.2.20-тармақ",
        "desc": "Ғимараттағы эвакуациялық жолдардың биіктігі спринклер жүйесін ескере отырып, кемінде 2,0 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Пәтерден баспалдақ-лифт торабына қашықтық (м)",
        "min": 0.05,
        "max": 40.0,
        "clause": "СП РК 3.02-101-2012, 4.2.32-тармақ",
        "desc": "Дәліздік және галереялық үйлерде пәтер есігінен баспалдақ-лифт торабына дейінгі қашықтық 40 м-ден аспауы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Терезе/еден ауданы қатынасы (1:X)",
        "min": 5.5,
        "max": 8.0,
        "clause": "СП РК 3.02-101-2012, 4.4.4.15, 4.4.10.12-тармақтар",
        "desc": "Тұрғын бөлмелер мен асүйлердегі жарық ойықтары ауданының еден ауданына қатынасы 1:5,5-тен артық емес және 1:8-ден кем болмауы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Тұрғын үй-жайдың төбе биіктігі (м)",
        "min": 2.50,
        "max": 3.50,
        "clause": "СП РК 3.02-101-2012, 4.1.2-тармақ, 1-кесте",
        "desc": "Тұрғын үй-жайлардың еденнен төбеге дейінгі биіктігі: III класс — кемінде 2,5 м, II класс — кемінде 2,7 м (құрастырмалы — 2,6 м), I класс — 3,0 м және одан жоғары.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Пәтер ішіндегі дәліз/холл биіктігі (м)",
        "min": 2.10,
        "max": 5.0,
        "clause": "СП РК 3.02-101-2012, 4.4.4.25-тармақ",
        "desc": "Пәтер ішіндегі дәліздер мен холлдардың биіктігі адамдардың қауіпсіз жүріп-тұруы үшін кемінде 2,1 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Ортақ бөлме (қонақ бөлме) ені (м)",
        "min": 3.00,
        "max": 15.0,
        "clause": "СП РК 3.02-101-2012, 4.4.4.10-тармақ",
        "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде ортақ бөлменің (қонақ бөлменің) ені кемінде 3,0 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Жатын бөлме ені (м)",
        "min": 2.40,
        "max": 15.0,
        "clause": "СП РК 3.02-101-2012, 4.4.4.10-тармақ",
        "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде жатын бөлменің ені кемінде 2,4 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Жатын бөлме ауданы (м²)",
        "min": 10.0,
        "max": 80.0,
        "clause": "СП РК 3.02-101-2012, 4.4.4.17-тармақ",
        "desc": "III–IV класты тұрғын үйлер мен шағын габаритті тұрғын үйде жатын бөлме ауданы кемінде 10 м² болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Кіреберіс тамбурының өлшемі (м)",
        "min": 1.65,
        "max": 10.0,
        "clause": "СП РК 3.02-101-2012, 4.4.2.12, 4.4.10.6-тармақтар",
        "desc": "Тұрғын үйдің негізгі кіреберісіндегі тамбур өлшемі климаттық ауданға қарай кемінде 1,65 м × 1,65 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "Пәтерден қоқыс клапанына қашықтық (м)",
        "min": 0.05,
        "max": 25.0,
        "clause": "СП РК 3.02-101-2012, 4.7.5.4-тармақ",
        "desc": "Пәтер есігінен ең жақын қоқыс құбырының жүктеу клапанына дейінгі қашықтық 25 м-ден аспауы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "МШТ қозғалыс жолының ені (м)",
        "min": 1.50,
        "max": 10.0,
        "clause": "СП РК 3.02-101-2012, 4.6.4-тармақ",
        "desc": "Мүмкіндігі шектеулі жандардың кресло-арбамен қозғалу жолының таза ені бір бағытта кемінде 1,5 м (қарсы қозғалыста — 1,8 м) болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "МШТ есік/ойық жарықтағы ені (м)",
        "min": 0.90,
        "max": 5.0,
        "clause": "СП РК 3.02-101-2012, 4.6.11-тармақ",
        "desc": "МШТ үшін бөлмелер мен дәліздерден баспалдақ торына шығатын есік және ашық ойықтардың жарықтағы ені кемінде 0,9 м болуы тиіс.",
    },
    {
        "object": "Көп пәтерлі тұрғын үй",
        "param": "МШТ табалдырық биіктігі (м)",
        "min": 0.0,
        "max": 0.014,
        "clause": "СП РК 3.02-101-2012, 4.6.6-тармақ",
        "desc": "Есік ойықтарында, әдетте, табалдырық болмауы керек; қажет болғанда табалдырық биіктігі 0,014 м-ден аспауы тиіс.",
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


if "last_check" not in st.session_state:
    st.session_state["last_check"] = None

st.title("📐 NormaLens — ҚР Құрылыс Нормаларын Тексеру")
st.caption("Сәулет студенттерінің курстық жобаларына арналған ЖИ-көмекші")

obj_type = st.selectbox("1. Нысан түрін таңдаңыз:", df_norms["object"].unique())
filtered_norms = df_norms[df_norms["object"] == obj_type].reset_index(drop=True)

with st.sidebar:
    st.header("📚 Нормалар білім базасы")
    st.info(
        f"**Анықтама:** Базада ҚР құрылыс нормалары (СП РК 3.02-101-2012, ҚР ҚН 3.02-01-2018, "
        f"2.02-01-2023, 3.02-07-2013, 2.04-01-2017, 3.06-01-2023) бойынша жалпы **{len(df_norms)}** талап бар. "
        f"Таңдалған нысан («{obj_type}») үшін **{len(filtered_norms)}** параметр тексеріледі."
    )
    st.dataframe(df_norms[["object", "param", "clause"]], hide_index=True, use_container_width=True)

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
from photo_analysis import photo_section

st.divider()
photo_section(NORMS_DATA)
