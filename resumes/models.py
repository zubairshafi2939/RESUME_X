from django.db import models

# Create your models here.
class Resume(models.Model):
    file = models.FileField(upload_to='resumes/')
    uploaded_at = models.DateTimeField(auto_now_add= True)
    raw_text = models.TextField(blank=True,null=True)
    something = models.TextField(blank=True,null=True)
    # phase 7 or 8 line aded
    generated_latex = models.TextField(blank=True, null=True)
    def __str__(self):
        return f"Resume #{self.id} - uploaded {self.uploaded_at.strftime('%Y-%m-%d')}"

class Template(models.Model):
    name = models.CharField(max_length=100)
    latex_content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return self.name

class ParsedData(models.Model):
    resume = models.ForeignKey(Resume, on_delete=models.CASCADE, related_name='parsed_data')
    structured_json = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f"ParsedData for Resume #{self.resume.id}"