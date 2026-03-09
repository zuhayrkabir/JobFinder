from django import forms
from .models import Job

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ["title", "description", "skills", "location", "salary", "remote", "visa_sponsorship","latitude", "longitude",]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control"}),
            "description": forms.Textarea(attrs={"class": "form-control", "rows": 6}),
            "skills": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "salary": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "remote": forms.CheckboxInput(attrs={"class": "form-check-input"}),
            "visa_sponsorship": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
        latitude = forms.FloatField(required=False, widget=forms.HiddenInput())
        longitude = forms.FloatField(required=False, widget=forms.HiddenInput())
