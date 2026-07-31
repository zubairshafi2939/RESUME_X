import pdfplumber
from google import genai
from django.conf import settings
import json

def extract_structured_data(raw_text):
    """
    Sends raw resume text to Gemini and asks it to return
    structured JSON (name, email, experience, education, skills).
    """
    client = genai.Client(api_key=settings.GEMINI_API_KEY)

    # This is the prompt — being explicit about the JSON structure
    # matters a lot here. Vague prompts = inconsistent output.
    prompt = f"""
    Extract the following information from this resume text and return
    ONLY valid JSON, no other text, no markdown code fences:

    {{
        "name": "",
        "email": "",
        "phone": "",
        "education": [{{"degree": "", "institution": "", "year": ""}}],
        "experience": [{{"title": "", "company": "", "duration": "", "description": ""}}],
        "skills": []
    }}

    Resume text:
    {raw_text}
    """

    response = client.models.generate_content(
        model="gemini-3.1-flash-lite",
        contents=prompt
    )
    cleaned = response.text.strip().replace('```json', '').replace('```', '').strip()

    structured_data = json.loads(cleaned)

    return structured_data


def extract_text_from_pdf(file_path):
    full_text = ""
    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text+"\n"
    return full_text