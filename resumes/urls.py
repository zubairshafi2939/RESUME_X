from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_resume, name='upload_resume'),
    path('upload-template/', views.upload_template, name='upload_template'),
    path('generate/<int:resume_id>/', views.generate_resume, name='generate_resume'),
    path('preview/<int:resume_id>/', views.preview_resume, name='preview_resume'),
    path('editor/<int:resume_id>/', views.editor_view, name='editor_view'),
    path('save/<int:resume_id>/', views.save_and_recompile, name='save_and_recompile'),
]