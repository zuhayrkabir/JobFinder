from django import forms
from django.contrib import admin
from django.contrib.admin import helpers
from django.contrib.admin.helpers import AdminForm
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.shortcuts import redirect
from django.urls import reverse
from django.db import models as dj_models
from .models import CandidateFilter
from .forms import AddJobSeekerForm, AddRecruiterForm
from .models import JobSeeker, Recruiter, Experience, Education, Project, Link

User = get_user_model()




# -------- JobSeeker: add = signup flow (email + password, optional profile); edit = profile form --------
class JobSeekerChangeForm(forms.ModelForm):
    """Edit existing JobSeeker: show user (read-only) and profile fields."""

    class Meta:
        model = JobSeeker
        fields = ("user", "headline", "location", "skills")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk:
            self.fields["user"].disabled = True


class ExperienceInline(admin.TabularInline):
    model = Experience
    extra = 1
    fields = ("company", "role", "start_date", "end_date", "description")


class EducationInline(admin.TabularInline):
    model = Education
    extra = 1
    fields = ("institution", "degree", "graduation_year")


class ProjectInline(admin.TabularInline):
    model = Project
    extra = 1
    fields = ("title", "description", "url")
    formfield_overrides = {
        dj_models.URLField: {"widget": forms.URLInput(attrs={"class": "vTextField"})}
    }

class LinkInline(admin.TabularInline):
    model = Link
    extra = 1
    fields = ("site", "url")
    formfield_overrides = {
        dj_models.URLField: {"widget": forms.URLInput(attrs={"class": "vTextField"})}
    }


@admin.register(JobSeeker)
class JobSeekerProfileAdmin(admin.ModelAdmin):
    list_display = ("user_email", "headline", "location", "latitude", "longitude",)
    list_display_links = ("user_email",)
    search_fields = ("user__email", "headline", "location", "skills")
    inlines = [ExperienceInline, EducationInline, ProjectInline, LinkInline]

    class Media:
        css = {"all": ("accounts/css/jobseeker_admin.css",)}

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            return AddJobSeekerForm
        return JobSeekerChangeForm

    def get_fieldsets(self, request, obj=None):
        if obj is None:
            return (
                (None, {"fields": ("email", "password1", "password2")}),
                ("Job Seeker Info (optional)", {"fields": ("headline", "location", "skills")}),
            )
        return (
            (None, {"fields": ("user",)}),
            ("Job Seeker Info", {"fields": ("headline", "location", "skills")}),
        )

    def add_view(self, request, form_url="", extra_context=None):
        """Same as signup: email + password (required), optional profile. Create user + group + JobSeeker."""
        form = AddJobSeekerForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            # Copy signup logic exactly
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password1"],
            )
            group, _ = Group.objects.get_or_create(name="JobSeeker")
            user.groups.add(group)
            seeker = JobSeeker.objects.create(
                user=user,
                headline=form.cleaned_data.get("headline") or "",
                location=form.cleaned_data.get("location") or "",
                skills=form.cleaned_data.get("skills") or "",
            )
            return redirect(reverse("admin:accounts_jobseeker_change", args=[seeker.pk]))
        fieldsets = list(self.get_fieldsets(request, obj=None))
        admin_form = AdminForm(form, fieldsets, self.get_prepopulated_fields(request, obj=None), (), model_admin=self)
        context = {
            **self.admin_site.each_context(request),
            "form": form,
            "adminform": admin_form,
            "opts": self.model._meta,
            "title": "Add %s" % self.model._meta.verbose_name,
            "subtitle": None,
            "object_id": None,
            "original": None,
            "inline_admin_formsets": [],
            "errors": helpers.AdminErrorList(form, []),
            "preserved_filters": self.get_preserved_filters(request),
        }
        return self.render_change_form(request, context, add=True, change=False, form_url=form_url)

    def user_email(self, obj):
        return obj.user.email

    user_email.short_description = "Email"
    user_email.admin_order_field = "user__email"


# -------- Recruiter: add = signup flow; edit = profile form --------
class RecruiterChangeForm(forms.ModelForm):
    """Edit existing Recruiter: show user (read-only) and First name, Last name, Company."""

    first_name = forms.CharField(max_length=150, required=False, label="First Name")
    last_name = forms.CharField(max_length=150, required=False, label="Last Name")

    class Meta:
        model = Recruiter
        fields = ("user", "company_name")
        labels = {"company_name": "Company"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.pk and self.instance.user_id:
            self.fields["user"].disabled = True
            self.fields["first_name"].initial = self.instance.user.first_name or ""
            self.fields["last_name"].initial = self.instance.user.last_name or ""

    def save(self, commit=True):
        obj = super().save(commit=commit)
        if commit and obj.user_id:
            obj.user.first_name = self.cleaned_data.get("first_name", "") or ""
            obj.user.last_name = self.cleaned_data.get("last_name", "") or ""
            obj.user.save(update_fields=["first_name", "last_name"])
        return obj


@admin.register(Recruiter)
class RecruiterProfileAdmin(admin.ModelAdmin):
    list_display = ("user_email", "company_name")
    list_display_links = ("user_email",)
    search_fields = ("user__email", "company_name")

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            return AddRecruiterForm
        return RecruiterChangeForm

    def get_fieldsets(self, request, obj=None):
        if obj is None:
            return (
                (None, {"fields": ("email", "password1", "password2")}),
                ("Recruiter Info (optional)", {"fields": ("first_name", "last_name", "company_name")}),
            )
        return (
            (None, {"fields": ("user",)}),
            ("Recruiter Info", {"fields": ("first_name", "last_name", "company_name")}),
        )

    def add_view(self, request, form_url="", extra_context=None):
        """Same as signup: email + password (required), optional profile. Create user + group + Recruiter."""
        form = AddRecruiterForm(request.POST or None)
        if request.method == "POST" and form.is_valid():
            # Copy signup logic exactly
            user = User.objects.create_user(
                email=form.cleaned_data["email"],
                password=form.cleaned_data["password1"],
            )
            user.first_name = form.cleaned_data.get("first_name") or ""
            user.last_name = form.cleaned_data.get("last_name") or ""
            user.save(update_fields=["first_name", "last_name"])
            group, _ = Group.objects.get_or_create(name="Recruiter")
            user.groups.add(group)
            recruiter = Recruiter.objects.create(
                user=user,
                company_name=form.cleaned_data.get("company_name") or "",
            )
            return redirect(reverse("admin:accounts_recruiter_change", args=[recruiter.pk]))
        fieldsets = list(self.get_fieldsets(request, obj=None))
        admin_form = AdminForm(form, fieldsets, self.get_prepopulated_fields(request, obj=None), (), model_admin=self)
        context = {
            **self.admin_site.each_context(request),
            "form": form,
            "adminform": admin_form,
            "opts": self.model._meta,
            "title": "Add %s" % self.model._meta.verbose_name,
            "subtitle": None,
            "object_id": None,
            "original": None,
            "inline_admin_formsets": [],
            "errors": helpers.AdminErrorList(form, []),
            "preserved_filters": self.get_preserved_filters(request),
        }
        return self.render_change_form(request, context, add=True, change=False, form_url=form_url)

    def user_email(self, obj):
        return obj.user.email

    user_email.short_description = "Email"
    user_email.admin_order_field = "user__email"

admin.site.register(CandidateFilter)
