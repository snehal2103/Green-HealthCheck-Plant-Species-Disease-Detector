# 🌿 GreenHealthCheck
### AI-Powered Plant Health & Disease Detection

GreenHealthCheck is an AI-powered plant analysis application that uses vision-language models to identify plant species, assess visible health conditions, and generate structured disease analysis with treatment and prevention suggestions.

Users can upload a plant image, view an AI-generated health report, and download the report as a PDF.

## 🎥 Demo
<img width="1917" height="858" alt="image" src="https://github.com/user-attachments/assets/64437a4d-9fe1-443e-8800-ced1952b00de" />

<img width="1917" height="862" alt="image" src="https://github.com/user-attachments/assets/b8befd2a-cd41-4bb7-b456-c3bbcd4b646c" />

<img width="1917" height="696" alt="image" src="https://github.com/user-attachments/assets/7ad7b6fb-c701-4888-9092-5a379265a24c" />


## ✨ Features
- Plant identification: species, scientific name, and category
- Structured JSON output, validated before display
- Health status and disease diagnosis
- Causes, symptoms, and treatment steps
- Non-plant image rejection (partial: landscape scenes can still pass)
- Confidence label (AI-assessed, not a measured probability)
- Session state, so results stay on screen after downloads
- Error handling for API failures and bad responses
- API key loaded from environment variables, not the code
- PDF report export with the plant photo

## ⚙️ How It Works

1. The user uploads a plant image through the Streamlit interface.
2. The image is encoded in Base64 format.
3. The image and analysis prompt are sent to a vision-language model through the Groq API.
4. The model analyzes the image and returns a structured JSON response.
5. The application displays the plant information and health assessment.
6. Users can download the generated analysis as a PDF report.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Application logic |
| Streamlit | Interactive web interface |
| Groq API | LLM inference |
| Qwen Vision Model | Image understanding and analysis |
| JSON | Structured model responses |
| FPDF2 | PDF report generation |

## ⚠️ Known Limitations

- Landscape images containing trees may sometimes be incorrectly accepted as plant images.
- Disease identification depends on visible symptoms and image quality.
- Confidence labels represent the model's own assessment, not statistically calibrated probabilities.
- The model may produce incorrect species or disease identifications.
- Treatment recommendations should be independently verified.

**Disclaimer:** GreenHealthCheck is an AI-assisted analysis tool and is not a substitute for professional advice from an agronomist or plant pathologist.

## 🚀 Installation & Setup

**1. Clone the repository**

```bash
git clone https://github.com/<your-username>/greenhealthcheck.git
cd greenhealthcheck
```

**2. Install dependencies**

```bash
pip install -r requirements.txt
```

**3. Configure the Groq API key**

Set your API key as an environment variable:

Windows:
```bash
set GROQ_API_KEY=your_api_key
```

macOS/Linux:
```bash
export GROQ_API_KEY=your_api_key
```

**4. Run the application**

```bash
streamlit run app.py
```

## 👩‍💻 Author

**Snehal Tripathi**

[GitHub](https://github.com/snehal2103) · [Portfolio](https://snehal2103.github.io/portfolio/)
