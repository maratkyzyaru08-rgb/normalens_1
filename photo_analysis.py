"""Сызба суретінен өлшемдерді Groq арқылы оқып, NORMS_DATA-мен салыстыру."""
import base64
import io
import json

import streamlit as st
from groq import Groq
from PIL import Image, ImageOps

VISION_MODEL = "qwen/qwen3.8-27b"


def _prepare(file) -> str:
    img = ImageOps.exif_transpose(Image.open(file)).convert("RGB")
    img.thumbnail((2000, 2000))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def _read_values(image_b64: str, params: list) -> dict:
    listing = "\n".join(f"{i}: {p}" for i, p in enumerate(params))
    prompt = (
        "Бұл сәулет сызбасы. Төмендегі параметрлердің сызбада ЖАЗЫЛҒАН мәндерін ғана оқы.\n"
        "Көзбен шамалама, масштабтан есептеме. Анық жазылмаса null қой.\n"
        "Мәнді параметр атауындағы бірлікке келтір (мысалы, 1200 мм = 1.2 м).\n"
        'JSON қайтар, кілт ретінде параметр нөмірі: {"0": 1.2, "1": null}\n\n' + listing
    )
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    answer = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0,
        max_completion_tokens=4000,
        response_format={"type": "json_object"},
        messages=[{"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url",
             "image_url": {"url": f"data:image/jpeg;base64,{image_b64}"}},
        ]}],
    )
    raw = json.loads(answer.choices[0].message.content)
    values = {}
    for i, param in enumerate(params):
        value = raw.get(str(i))
        if isinstance(value, (int, float)):
            values[param] = float(value)
    return values


def _explain(obj: str, norms: list, checked: list) -> str:
    base = "\n".join(f"- {n['param']}: {n['min']}–{n['max']}; {n['clause']}; {n['desc']}" for n in norms)
    result = "\n".join(f"- {r['Параметр']}: {r['Мәні']} → {r['Нәтиже']} ({r['Тармақ']})" for r in checked)
    client = Groq(api_key=st.secrets["GROQ_API_KEY"])
    answer = client.chat.completions.create(
        model=VISION_MODEL,
        temperature=0.25,
        max_completion_tokens=4000,
        messages=[
            {"role": "system", "content":
                "Сен ҚР құрылыс нормалары бойынша сәулет студенттеріне көмектесетін сарапшысың. "
                "Тек берілген білім базасына сүйен, норма ойдан шығарма. Нәтиже мәртебесін өзгертпе. "
                "Әр параметрге тармақты көрсетіп, қазақша қысқа түсіндірме бер, "
                "сәйкес емес болса нақты сәулеттік түзету ұсын."},
            {"role": "user", "content":
                f"Нысан: {obj}\n\nБІЛІМ БАЗАСЫ:\n{base}\n\nТЕКСЕРУ НӘТИЖЕСІ:\n{result}"},
        ],
    )
    # Модельдің ішкі ойлау мәтіні көрсетілмейді
    text = answer.choices[0].message.content or ""
    if "<think>" in text:
        text = text.partition("</think>")[2]
    if not text.strip():
        raise ValueError("бос жауап келді")
    return text.strip()


def photo_section(norms_data: list):
    st.subheader("📷 Сызба суретінен тексеру")
    obj = st.selectbox("Нысан түрі", list(dict.fromkeys(n["object"] for n in norms_data)),
                       key="photo_object")
    norms = [n for n in norms_data if n["object"] == obj]
    photo = st.file_uploader("Өлшемдері анық көрінетін сурет",
                             type=["jpg", "jpeg", "png"], key="photo_file")
    if photo is None:
        return
    st.image(photo)

    # Басқа сурет не нысан таңдалса, ескі мәндер көрсетілмейді
    current = (photo.name, photo.size, obj)
    if st.button("Өлшемдерді оқу", type="primary"):
        try:
            with st.spinner("Сызба оқылып жатыр..."):
                values = _read_values(_prepare(photo), [n["param"] for n in norms])
            st.session_state["photo_result"] = (current, values)
        except Exception as e:
            st.error(f"Сызбаны оқу мүмкін болмады: {e}")
