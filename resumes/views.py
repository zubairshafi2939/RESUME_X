from django.shortcuts import render,redirect
from .forms import ResumeUploadForm
from .utils import extract_text_from_pdf,extract_structured_data
from .models import ParsedData
import json
# Create your views here.
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST,request.FILES)
        if form.is_valid():
            resume = form.save()
            extracted_text = extract_text_from_pdf(resume.file.path)
            resume.raw_text = extracted_text
            resume.something = extracted_text
            resume.save()
            if extracted_text:
                try:
                    structured_data = extract_structured_data(extracted_text)
                    ParsedData.objects.create(
                        resume=resume,
                        structured_json=structured_data
                    )
                except json.JSONDecodeError:
                    pass

            return redirect('upload_resume')
    else:
        form = ResumeUploadForm()

    return render(request,'resumes/upload.html',{'form':form})
