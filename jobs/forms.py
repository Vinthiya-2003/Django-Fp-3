# jobs/forms.py

from django import forms
from .models import Application, Job

class JobSearchForm(forms.Form):
    keyword = forms.CharField(required=False, label='Keyword')
    location = forms.CharField(required=False, label='Location')

class ApplicationForm(forms.ModelForm):
    class Meta:
        model = Application
        fields = ['resume']
