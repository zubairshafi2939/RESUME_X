from django import forms
from .models import Resume
from .models import Template
class TemplateUploadForm(forms.ModelForm):
    class Meta:
        model = Template
        fields = ['name', 'latex_content']

        
class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ['file']
        