import json
import os
import re
import urllib.error
import urllib.request
import streamlit as st
import pandas as pd
from fpdf import FPDF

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


def normalize_pdf_text(text: str) -> str:
    if not text:
        return ""
    replacements = {
        "\u00a0": " ",
        "\u202f": " ",
        "\u2009": " ",
        "\u2014": "-",
        "\u2013": "-",
        "\u2012": "-",
        "\u2212": "-",
        "\u2022": "*",
        "\u25aa": "*",
        "\u2705": "[Сәйкес]",
        "\u274c": "[Сәйкес емес]",
        "«": "\"",
        "»": "\"",
        "\u201c": "\"",
        "\u201d": "\"",
        "\u2018": "'",
        "\u2019": "'",
    }
    for src, dst in replacements.items():
        text = text.replace(src, dst)

    for sym in ["**", "*", "`", "#"]:
        text = text.replace(sym, "")

    text = re.sub(r"\s*-\s*-\s*", "\n\n", text)
    return text.strip()


def to_ascii(text: str) -> str:
    text = normalize_pdf_text(text)
    translit = {
        "а": "a", "А": "A", "ә": "a", "Ә": "A",
        "б": "b", "Б": "B", "в": "v", "В": "V",
        "г": "g", "Г": "G", "ғ": "g", "Ғ": "G",
        "д": "d", "Д": "D", "е": "e", "Е": "E",
        "ё": "yo", "Ё": "Yo", "ж": "zh", "Ж": "Zh",
        "з": "z", "З": "Z", "и": "i", "И": "I",
        "й": "y", "Й": "Y", "к": "k", "К": "K",
        "қ": "q", "Қ": "Q", "л": "l", "Л": "L",
        "м": "m", "М": "M", "н": "n", "Н": "N",
        "ң": "n", "Ң": "N", "о": "o", "О": "O",
        "ө": "o", "Ө": "O", "п": "p", "П": "P",
        "р": "r", "Р": "R", "с": "s", "С": "S",
        "т": "t", "Т": "T", "у": "u", "У": "U",
        "ұ": "u", "Ұ": "U", "ү": "u", "Ү": "U",
        "ф": "f", "Ф": "F", "х": "kh", "Х": "Kh",
        "һ": "h", "Һ": "H", "ц": "ts", "Ц": "Ts",
        "ч": "ch", "Ч": "Ch", "ш": "sh", "Ш": "Sh",
        "щ": "shch", "Щ": "Shch", "ъ": "", "Ъ": "",
        "ы": "y", "Ы": "Y", "і": "i", "І": "I",
        "ь": "", "Ь": "", "э": "e", "Э": "E",
        "ю": "yu", "Ю": "Yu", "я": "ya", "Я": "Ya",
    }
    out = []
    for ch in text:
        if ch in translit:
            out.append(translit[ch])
        else:
            out.append(ch.encode("latin-1", errors="replace").decode("latin-1"))
    return "".join(out)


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
                    "қазақ тілінде қысқа әрі нақты түсіндірме мен сәулеттік ұсыныс бер. "
                    "Арнайы эмодзи мен қос сызықша (--) қолданба."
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


def _find_ttf_font() -> str | None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    local_candidates = [
        "DejaVuSans.ttf",
        os.path.join(base_dir, "DejaVuSans.ttf"),
        os.path.join(base_dir, "fonts", "DejaVuSans.ttf"),
        "fonts/DejaVuSans.ttf",
        "/tmp/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in local_candidates:
        if os.path.exists(path) and os.path.getsize(path) > 10000:
            return path

    font_urls = [
        "https://github.com/dejavu-fonts/dejavu-fonts/raw/master/ttf/DejaVuSans.ttf",
        "https://raw.githubusercontent.com/dejavu-fonts/dejavu-fonts/master/ttf/DejaVuSans.ttf",
    ]
    tmp_path = "/tmp/DejaVuSans.ttf"
    for url in font_urls:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "NormaLens-Streamlit/1.0"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = resp.read()
            if len(data) > 10000:
                with open(tmp_path, "wb") as f:
                    f.write(data)
                return tmp_path
        except Exception:
            continue

    return None


def build_pdf_bytes(obj_name: str, check_results: list, ai_summary: str) -> tuple[bytes, bool]:
    pdf = FPDF()
    pdf.set_margins(15, 15, 15)
    pdf.add_page()
    usable_w = pdf.w - pdf.l_margin - pdf.r_margin

    font_path = _find_ttf_font()
    use_unicode = False
    if font_path:
        try:
            pdf.add_font("KazFont", "", font_path)
            use_unicode = True
        except Exception:
            use_unicode = False

    def prep(s: str) -> str:
        s = normalize_pdf_text(s)
        return s if use_unicode else to_ascii(s)

    font_name = "KazFont" if use_unicode else "Helvetica"

    pdf.set_font(font_name, size=14)
    pdf.set_x(pdf.l_margin)
    pdf.multi_cell(usable_w, 8, text=prep(f"NormaLens есебі — {obj_name}"))
    pdf.ln(3)

    pdf.set_font(font_name, size=10)
    for r in check_results:
        status = "Сәйкес" if "Сәйкес" in r["Нәтиже"] and "емес" not in r["Нәтиже"] else "Сәйкес емес"
        line = f"- {r['Параметр']}: {r['Енгізілген мән']} [{status}] - {r['Тармақ']}"
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(usable_w, 7, text=prep(line))
        pdf.ln(1)

    if ai_summary:
        pdf.ln(3)
        pdf.set_font(font_name, size=12)
        pdf.set_x(pdf.l_margin)
        pdf.multi_cell(usable_w, 8, text=prep("Сарапшы түсіндірмесі және ұсынысы:"))
        pdf.ln(1)

        pdf.set_font(font_name, size=10)
        for raw_line in normalize_pdf_text(ai_summary).splitlines():
            line_clean = prep(raw_line)
            if not line_clean:
                pdf.ln(2)
                continue
            pdf.set_x(pdf.l_margin)
            pdf.multi_cell(usable_w, 6.5, text=line_clean)
            pdf.ln(1.5)

    return bytes(pdf.output()), use_unicode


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

    try:
        pdf_bytes, pdf_unicode_ok = build_pdf_bytes(obj_type, results, ai_text)
        if not pdf_unicode_ok:
            st.warning(
                "DejaVuSans.ttf шрифті табылмады және автоматты жүктеу өтпеді — PDF латын транслитерациясымен түзілді."
            )
        st.download_button(
            "📄 PDF-есепті жүктеу",
            data=pdf_bytes,
            file_name="NormaLens_Report.pdf",
            mime="application/pdf",
        )
    except Exception as pdf_err:
        st.warning(f"PDF жасау кезінде қате шықты: {pdf_err}")
