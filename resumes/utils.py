import pdfplumber
from google import genai
from django.conf import settings
import json
import requests

def compile_latex_to_pdf(latex_content):
    """
    Sends LaTeX source to the LaTeX.Online API and returns the compiled
    PDF as raw bytes (or None if compilation fails).
    """
    url = "https://latexonline.cc/compile"
    response = requests.get(url, params={"text": latex_content})
    if response.status_code == 200:
        return response.content
    return None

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

def reflow_to_latex(template_content, structured_data):
    """
    Takes a LaTeX template string (with <<MARKER>> placeholders) and a
    dict of structured resume data, and returns the filled-in LaTeX string.
    """
    # Start with the raw template — we'll do string replacements on this
    output = template_content

    # --- Simple single-value fields ---
    # .get() with a default '' avoids a KeyError if a field is missing
    output = output.replace('<<NAME>>', structured_data.get('name', ''))
    output = output.replace('<<EMAIL>>', structured_data.get('email', ''))
    output = output.replace('<<PHONE>>', structured_data.get('phone', ''))

    # --- Education (a list of dicts) ---
    # We need to turn this list into actual LaTeX markup, not just text
    education_entries = []
    for edu in structured_data.get('education', []):
        # \textbf{} is LaTeX bold, \\ is a LaTeX line break
        entry = f"\\textbf{{{edu.get('degree', '')}}} \\\\ {edu.get('institution', '')}, {edu.get('year', '')}"
        education_entries.append(entry)

    # Join multiple entries with a blank line between them (LaTeX paragraph break)
    education_latex = "\n\n".join(education_entries)
    output = output.replace('<<EDUCATION>>', education_latex)

    # --- Experience (also a list of dicts) ---
    experience_entries = []
    for exp in structured_data.get('experience', []):
        entry = f"\\textbf{{{exp.get('title', '')}}} — {exp.get('company', '')} \\\\ {exp.get('description', '')}"
        experience_entries.append(entry)

    experience_latex = "\n\n".join(experience_entries)
    output = output.replace('<<EXPERIENCE>>', experience_latex)

    # --- Skills (a flat list of strings) ---
    # Join with LaTeX's itemize-friendly comma separation for now (simplest option)
    skills_latex = ", ".join(structured_data.get('skills', []))
    output = output.replace('<<SKILLS>>', skills_latex)

    return output

from resumes.models import Resume
from resumes.utils import compile_latex_to_pdf

resume = Resume.objects.get(id=7) 
pdf_bytes = compile_latex_to_pdf(resume.generated_latex)

if pdf_bytes:
   
    with open('test_output.pdf', 'wb') as f:
        f.write(pdf_bytes)
    print("Success — check test_output.pdf")
else:
    print("Compilation failed")