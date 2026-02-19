from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.password_validation import validate_password
from django.forms.utils import ErrorList
from django.utils.safestring import mark_safe
from .models import CustomUser
from django import forms
from django.forms import inlineformset_factory
from .models import JobSeeker, Experience, Education, Project, Recruiter, Link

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
        fields = ["headline", "skills", "location"]
        widgets = {
            "headline": forms.TextInput(attrs={"class": "form-control"}),
            "location": forms.TextInput(attrs={"class": "form-control"}),
            "skills": forms.Textarea(attrs={"class": "form-control", "rows": 4}),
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

class AddJobSeekerForm(forms.Form):
    """Same as signup: email + password (required). Optional profile fields. Creates user + group + JobSeeker."""
    email = forms.EmailField(required=True, label="Email")
    password1 = forms.CharField(required=True, widget=forms.PasswordInput(), label="Password")
    password2 = forms.CharField(required=True, widget=forms.PasswordInput(), label="Password confirmation")
    headline = forms.CharField(max_length=255, required=False)
    location = forms.CharField(max_length=100, required=False)
    skills = forms.CharField(widget=forms.Textarea(attrs={"rows": 4}), required=False)

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

    def clean(self):
        super().clean()
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError({"password2": "The two password fields didn't match."})
            validate_password(password1)
        return self.cleaned_data


class AddRecruiterForm(forms.Form):
    """Same as signup: email + password (required). Optional profile fields. Creates user + group + Recruiter."""
    email = forms.EmailField(required=True, label="Email")
    password1 = forms.CharField(required=True, widget=forms.PasswordInput(), label="Password")
    password2 = forms.CharField(required=True, widget=forms.PasswordInput(), label="Password confirmation")
    first_name = forms.CharField(max_length=150, required=False, label="First Name")
    last_name = forms.CharField(max_length=150, required=False, label="Last Name")
    company_name = forms.CharField(max_length=255, required=False, label="Company")

    def clean_email(self):
        email = self.cleaned_data.get("email")
        if email and CustomUser.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("A user with that email already exists.")
        return email

    def clean(self):
        super().clean()
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        if password1 and password2:
            if password1 != password2:
                raise forms.ValidationError({"password2": "The two password fields didn't match."})
            validate_password(password1)
        return self.cleaned_data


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

LinkFormSet = inlineformset_factory(
    JobSeeker,
    Link,
    fields=["site", "url"],
    extra=0,
    can_delete=True,
    widgets={
        "site": forms.TextInput(attrs={"class": "form-control"}),
        "url": forms.URLInput(attrs={"class": "form-control", "placeholder": "https://..."}),
    },
)