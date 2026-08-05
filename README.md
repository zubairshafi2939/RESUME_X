
# ResumeX (DJANGO)

Upload a PDF resume, extract structured data via Gemini AI, and reflow it into a chosen LaTeX template — with a live in-browser editor and PDF preview.

## Features
- PDF resume parsing (pdfplumber)
- AI-powered structured data extraction (Google Gemini)
- Multiple LaTeX template support
- In-browser LaTeX editor (CodeMirror 6) with live recompile
- Instant PDF preview

## Setup

1. Clone the repo:
```bash
   git clone https://github.com/zubairshafi2939/RESUME_X.git
   cd RESUME_X
```

2. Create a virtual environment and install dependencies:
```bash
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
```

3. Copy the example env file and add your own Gemini API key:
```bash
   cp .env.example .env
```
   Get a free key at [Google AI Studio](https://aistudio.google.com/apikey).

4. Run migrations and start the server:
```bash
   python manage.py migrate
   python manage.py createsuperuser
   python manage.py runserver
```

5. Visit `http://127.0.0.1:8000/resumes/upload/` to get started, or `/admin/` to manage templates directly.

## Tech Stack
Django, Google Gemini API, pdfplumber, CodeMirror 6, LaTeX.Online