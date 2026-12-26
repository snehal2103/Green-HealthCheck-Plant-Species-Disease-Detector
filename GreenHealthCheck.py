import base64
import io
import json

import streamlit as st
from fpdf import FPDF
from groq import Groq

# ------------------------------------------------------
# 1. GROQ CLIENT (reads GROQ_API_KEY from environment)
# ------------------------------------------------------
client = Groq(api_key="YOUR_GROQ_API_KEY_HERE")  # replace with
MODEL = "qwen/qwen3.8-27b"

# ------------------------------------------------------
# STREAMLIT PAGE CONFIG
# ------------------------------------------------------
st.set_page_config(
    page_title="Green HealthCheck-Plant Species & Disease Detector",
    page_icon="🌿",
    layout="wide",
)

# ------------------------------------------------------
# PROMPT: model returns JSON, app shows it in your 9-point format
# ------------------------------------------------------
PROMPT = """
Identify the plant in this image and analyze whether it has any disease.
Return ONLY a JSON object with exactly these keys:
{
  "is_plant": true or false,
  "plant_species_name": string,
  "scientific_name": string,
  "plant_type": "Tree" | "Flower" | "Herb" | "Shrub" | "Leaf" | "Other",
  "key_identifiable_features": [string],
  "is_healthy": "Yes" | "No" | "Unknown",
  "disease_name": string or null,
  "cause_of_disease": string,
  "symptoms_visible": [string],
  "recommended_treatment_and_prevention": [string],
  "confidence_label": "high" | "medium" | "low"
}
Rules:
- If the image does not show a plant, set is_plant to false and leave the other fields empty.
- If the plant is healthy, set disease_name to null and cause_of_disease to "Not applicable".
- Use "low" for confidence_label when the photo is blurry, partly visible, or the condition is unclear.
- Keep each item short and easy to understand.
"""

# Your 9-point layout: (section title, [(label, key), ...])
SECTIONS = [
    ("🌿 Plant Information", [
        ("Plant Species Name", "plant_species_name"),
        ("Scientific Name", "scientific_name"),
        ("Plant Type", "plant_type"),
        ("Key Identifiable Features", "key_identifiable_features"),
    ]),
    ("🩺 Health & Disease Diagnosis", [
        ("Is the Plant Healthy?", "is_healthy"),
        ("Disease Name", "disease_name"),
        ("Cause of Disease", "cause_of_disease"),
        ("Symptoms Visible in Image", "symptoms_visible"),
        ("Recommended Treatment & Prevention", "recommended_treatment_and_prevention"),
    ]),
]


def analyze(image_url):
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[{
            "role": "user",
            "content": [
                {"type": "text", "text": PROMPT},
                {"type": "image_url", "image_url": {"url": image_url}},
            ],
        }],
        response_format={"type": "json_object"},
        temperature=0.2,
        max_completion_tokens=900,
    )
    return json.loads(resp.choices[0].message.content)


def fmt(value):
    if isinstance(value, list):
        return "; ".join(str(v) for v in value) if value else "Not visible"
    if value in (None, ""):
        return "Not visible"
    return str(value)


def latin(text):
    # Built-in PDF fonts only support Latin-1, so emojis and other characters are replaced
    return str(text).encode("latin-1", "replace").decode("latin-1")


def show_report(d):
    st.markdown("## 🧾 Analysis Report")
    n = 0
    for title, fields in SECTIONS:
        st.markdown(f"### {title}")
        for label, key in fields:
            n += 1
            st.markdown(f"**{n}. {label}** — {fmt(d.get(key))}")
    st.caption("AI-generated. Not a substitute for advice from an agronomist or plant pathologist.")


def make_pdf(image_bytes, mime_type, d):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(46, 125, 50)
    pdf.cell(0, 12, "Plant Analysis Report", new_x="LMARGIN", new_y="NEXT")

    img_type = "PNG" if "png" in mime_type else "JPG"
    y = pdf.get_y()
    pdf.image(io.BytesIO(image_bytes), x=10, y=y, h=70, type=img_type)
    pdf.set_y(y + 76)

    n = 0
    for title, fields in SECTIONS:
        clean_title = " ".join(title.split()[1:])  # drop the emoji
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(46, 125, 50)
        pdf.cell(0, 9, latin(clean_title), new_x="LMARGIN", new_y="NEXT")

        for label, key in fields:
            n += 1
            pdf.set_font("Helvetica", "B", 11)
            pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(0, 6, latin(f"{n}. {label}"), new_x="LMARGIN", new_y="NEXT")
            pdf.set_font("Helvetica", "", 11)
            pdf.multi_cell(0, 6, latin(fmt(d.get(key))), new_x="LMARGIN", new_y="NEXT")
            pdf.ln(2)

    pdf.ln(4)
    pdf.set_font("Helvetica", "I", 9)
    pdf.set_text_color(120, 120, 120)
    pdf.multi_cell(0, 5,
                   "AI-generated report. Not a substitute for advice from an agronomist or plant pathologist.",
                   new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())


# ------------------------------------------------------
# SIDEBAR (your original)
# ------------------------------------------------------
with st.sidebar:
    st.title("🌿 GreenHealthCheck")
    st.write("Upload any plant image and get:")
    st.markdown("""
    - ✅ Plant Species
    - ✅ Scientific Name
    - ✅ Plant Category
    - ✅ Key Visual Features
    - 🌡️ **Health Status**
    - 🦠 **Disease Name (if infected)**
    - 💊 **Treatment Suggestions**
    """)

# ------------------------------------------------------
# HEADER
# ------------------------------------------------------
st.markdown("<h1 style='text-align:center;'>🌱 Plant Species & Disease Identification</h1>",
            unsafe_allow_html=True)
st.write("Upload a plant image and let AI analyze it for species and health condition.")

# ------------------------------------------------------
# UPLOAD AND ANALYSIS
# ------------------------------------------------------
uploaded = st.file_uploader("📸 Upload a plant image", type=["jpg", "jpeg", "png"])

if uploaded:
    image_bytes = uploaded.getvalue()
    mime_type = uploaded.type or "image/jpeg"

    col1, col2 = st.columns([1.5, 1])
    with col1:
        st.image(image_bytes, caption="Uploaded Image", use_column_width=True)
    with col2:
        st.success("Image uploaded successfully!")
        analyze_btn = st.button("🔍 Analyze Plant")

    if analyze_btn:
        image_url = f"data:{mime_type};base64,{base64.b64encode(image_bytes).decode('utf-8')}"
        with st.spinner("Analyzing plant... ⏳"):
            try:
                data = analyze(image_url)
                st.session_state["report"] = {
                    "name": uploaded.name,
                    "data": data,
                    "image": image_bytes,
                    "mime": mime_type,
                }
            except Exception as e:
                st.error(f"Could not analyze the image. Try a clearer photo. ({e})")

    # Keep the report on screen, including after the download click reruns the app
    report = st.session_state.get("report")
    if report and report["name"] == uploaded.name:
        d = report["data"]
        if not d.get("is_plant"):
            st.warning("This doesn't look like a plant. Please upload a clear leaf or plant photo.")
        else:
            if d.get("confidence_label") == "low":
                st.info("⚠️ Not sure about this result. Try a clearer photo of the leaves.")
            show_report(d)
            st.download_button(
                "📄 Download Report (PDF)",
                data=make_pdf(report["image"], report["mime"], d),
                file_name="plant_report.pdf",
                mime="application/pdf",
            )
else:
    st.warning("📤 Please upload an image to begin analysis.")

# ------------------------------------------------------
# FOOTER
# ------------------------------------------------------
st.markdown("---")
st.caption("🌿 Built with ❤️ using Streamlit")