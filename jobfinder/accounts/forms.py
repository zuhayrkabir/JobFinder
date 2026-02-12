from django.contrib.auth.forms import UserCreationForm
from django.forms.utils import ErrorList
from django.utils.safestring import mark_safe
from .models import CustomUser
from django import forms
from django.forms import inlineformset_factory
from .models import JobSeeker, Experience, Education, Project, Recruiter

class CustomErrorList(ErrorList):
    def __str__(self):
        if not self:
            return ''
        return mark_safe(''.join([f'<div class="alert alert-danger" role="alert">{e}</div>' for e in self]))
class CustomUserCreationForm(UserCreationForm):
    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ('email', 'password1', 'password2')
    def __init__(self, *args, **kwargs):
        super(CustomUserCreationForm, self).__init__(*args, **kwargs)
        for fieldname in self.fields:
            self.fields[fieldname].help_text = None
            self.fields[fieldname].widget.attrs.update({'class': 'form-control'})




class JobSeekerForm(forms.ModelForm):
    class Meta:
        model = JobSeeker
        fields = ["headline", "skills", "location", "links"]
        widgets = {
            "headline": forms.TextInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "skills": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
            "links": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


ExperienceFormSet = inlineformset_factory(
    JobSeeker,
    Experience,
    fields=["company", "role", "start_date", "end_date", "description"],
    extra=0,
    can_delete=True,
    widgets={
        "company": forms.TextInput(attrs={"class": "form-control"}),
        "role": forms.TextInput(attrs={"class": "form-control"}),
        "start_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        "end_date": forms.DateInput(attrs={"class": "form-control", "type": "date"}),
        "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
    },
)

EducationFormSet = inlineformset_factory(
    JobSeeker,
    Education,
    fields=["institution", "degree", "graduation_year"],
    extra=0,
    can_delete=True,
    widgets={
        "institution": forms.TextInput(attrs={"class": "form-control"}),
        "degree": forms.TextInput(attrs={"class": "form-control"}),
        "graduation_year": forms.TextInput(attrs={"class": "form-control"}),
    },
)

class RecruiterForm(forms.Form):
    """Form for editing recruiter display info: first/last name (on User) and company (on Recruiter)."""
    first_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    last_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))
    company_name = forms.CharField(max_length=255, required=False, widget=forms.TextInput(attrs={"class": "form-control"}))


ProjectFormSet = inlineformset_factory(
    JobSeeker,
    Project,
    fields=["title", "description", "url"],
    extra=0,
    can_delete=True,
    widgets={
        "name": forms.TextInput(attrs={"class": "form-control"}),
        "description": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        "url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
    },
)