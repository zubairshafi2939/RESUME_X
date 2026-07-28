from django.contrib import admin
from .models import Resume, Template, ParsedData
# Register your models here.

admin.site.register(Resume)
admin.site.register(Template)
admin.site.register(ParsedData)
