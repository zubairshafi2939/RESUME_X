from django.shortcuts import render,redirect
from .forms import ResumeUploadForm, TemplateUploadForm
from .utils import extract_text_from_pdf, extract_structured_data, reflow_to_latex
from .models import ParsedData, Resume, Template
import json
from django.http import HttpResponse
from .utils import compile_latex_to_pdf
from django.views.decorators.csrf import csrf_exempt

def save_and_recompile(request, resume_id):
    if request.method == 'POST':
        resume = Resume.objects.get(id=resume_id)
        data = json.loads(request.body)

        # Overwrite generated_latex with whatever the user edited in CodeMirror
        resume.generated_latex = data.get('latex', '')
        resume.save()

        return HttpResponse(status=200)

    return HttpResponse(status=405)  # Method Not Allowed

def editor_view(request, resume_id):
    resume = Resume.objects.get(id=resume_id)
    return render(request, 'resumes/editor.html', {'resume': resume})

def preview_resume(request, resume_id):
    resume = Resume.objects.get(id=resume_id)

    if not resume.generated_latex:
        # No LaTeX generated yet — nothing to compile
        return HttpResponse("No generated LaTeX found for this resume yet.", status=400)

    pdf_bytes = compile_latex_to_pdf(resume.generated_latex)

    if pdf_bytes is None:
        # Compilation failed — likely a LaTeX syntax error somewhere
        return HttpResponse("LaTeX compilation failed.", status=500)

    # content_type tells the browser this is a PDF, not plain text —
    # this is what makes it render inline instead of downloading as garbage
    response = HttpResponse(pdf_bytes, content_type='application/pdf')

    # 'inline' means show it in the browser tab; 'attachment' would force download
    response['Content-Disposition'] = f'inline; filename="resume_{resume.id}.pdf"'

    return response

# Create your views here.
def generate_resume(request, resume_id):
    # get_or_404-style manual lookup — resume_id comes from the URL
    resume = Resume.objects.get(id=resume_id)

    # Grab this resume's parsed data (created back in Phase 5)
    # .first() because our ForeignKey's related_name is 'parsed_data'
    parsed = resume.parsed_data.first()

    # For now, just use whichever Template was uploaded first
    template = Template.objects.first()

    if parsed and template:
        final_latex = reflow_to_latex(template.latex_content, parsed.structured_json)
        resume.generated_latex = final_latex
        resume.save()

    return redirect('upload_resume')
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST, request.FILES)

        if form.is_valid():
            resume = form.save()

            # Phase 4: extract text
            extracted_text = extract_text_from_pdf(resume.file.path)
            resume.raw_text = extracted_text
            resume.save()

            if extracted_text:
                try:
                    # Phase 5: AI structuring
                    structured_data = extract_structured_data(extracted_text)
                    ParsedData.objects.create(resume=resume, structured_json=structured_data)

                    # Phase 7: reflow using whichever template exists
                    # (Step 4 below replaces this with real template selection)
                    template = Template.objects.first()
                    if template:
                        final_latex = reflow_to_latex(template.latex_content, structured_data)
                        resume.generated_latex = final_latex
                        resume.save()

                except json.JSONDecodeError:
                    pass

            # Instead of redirecting back to the blank upload form,
            # send the user straight into the editor for THIS resume
            return redirect('editor_view', resume_id=resume.id)

    else:
        form = ResumeUploadForm()

    return render(request, 'resumes/upload.html', {'form': form})

def upload_template(request):
    if request.method == 'POST':
        form = TemplateUploadForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('upload_template')
    else:
        form = TemplateUploadForm()

    return render(request, 'resumes/upload_template.html', {'form': form})
