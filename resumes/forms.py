from django import forms
from .models import Resume
from .models import Template

class TemplateUploadForm(forms.ModelForm):
    
    class Meta:
        model = Template
        fields = ['name', 'latex_content']

        
class ResumeUploadForm(forms.ModelForm):
    template = forms.ModelChoiceField(
            queryset=Template.objects.all(),
            empty_label="Select a template",
            required=True
        )
    class Meta:
        model = Resume
        fields = ['file']
        