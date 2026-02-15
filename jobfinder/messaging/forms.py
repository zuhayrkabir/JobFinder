from django import forms
from django.contrib.auth import get_user_model

User = get_user_model()

class StartThreadForm(forms.Form):
    recipient = forms.ModelChoiceField(
        queryset=User.objects.none(),
        label="Message a candidate",
        widget=forms.Select(attrs={"class": "form-control"})
    )

    def __init__(self, *args, queryset=None, **kwargs):
        super().__init__(*args, **kwargs)
        if queryset is not None:
            self.fields["recipient"].queryset = queryset
