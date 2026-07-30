from django.shortcuts import render,redirect
from .forms import ResumeUploadForm
from .utils import extract_text_from_pdf
# Create your views here.
def upload_resume(request):
    if request.method == 'POST':
        form = ResumeUploadForm(request.POST,request.FILES)
        if form.is_valid():
            resume = form.save()
            extracted_text = extract_text_from_pdf(resume.file.path)
            resume.raw_text = extracted_text
            resume.save()
            return redirect('upload_resume')
    else:
        form = ResumeUploadForm()

    return render(request,'resumes/upload.html',{'form':form})
