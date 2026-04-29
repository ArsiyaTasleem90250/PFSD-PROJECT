from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

from .models import CustomUser, Election, IssueReport, ObserverNote


class StyledFormMixin:
    field_class = "form-control"

    def apply_styling(self):
        for field in self.fields.values():
            css_class = field.widget.attrs.get("class", "")
            field.widget.attrs["class"] = f"{css_class} {self.field_class}".strip()


class LoginForm(StyledFormMixin, AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={"placeholder": "Username"}),
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Password"}),
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.apply_styling()


class SignUpForm(StyledFormMixin, UserCreationForm):
    role = forms.ChoiceField(
        choices=(
            (CustomUser.Roles.ADMIN, "Admin"),
            (CustomUser.Roles.CITIZEN, "Citizen"),
            (CustomUser.Roles.OBSERVER, "Election Observer"),
        ),
        widget=forms.RadioSelect,
    )

    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "username", "email", "role")
        widgets = {
            "first_name": forms.TextInput(attrs={"placeholder": "First name"}),
            "last_name": forms.TextInput(attrs={"placeholder": "Last name"}),
            "username": forms.TextInput(attrs={"placeholder": "Username"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email address"}),
        }
        help_texts = {
            "username": "",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        self.fields["password1"].widget.attrs["placeholder"] = "Password"
        self.fields["password2"].widget.attrs["placeholder"] = "Confirm password"
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""
        self.apply_styling()


class IssueReportForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = IssueReport
        fields = ("election", "category", "priority", "location", "description")
        widgets = {
            "election": forms.Select(),
            "category": forms.Select(),
            "priority": forms.Select(),
            "location": forms.TextInput(attrs={"placeholder": "Polling station or area"}),
            "description": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Describe the issue clearly and factually.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["election"].queryset = Election.objects.order_by("polling_date", "title")
        self.apply_styling()


class ObserverNoteForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = ObserverNote
        fields = ("election", "polling_station", "summary", "severity", "details")
        widgets = {
            "election": forms.Select(),
            "polling_station": forms.TextInput(attrs={"placeholder": "Polling station name"}),
            "summary": forms.TextInput(attrs={"placeholder": "Short observation summary"}),
            "severity": forms.Select(),
            "details": forms.Textarea(
                attrs={
                    "rows": 5,
                    "placeholder": "Capture turnout, compliance, queue management, and any concern.",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["election"].queryset = Election.objects.order_by("polling_date", "title")
        self.apply_styling()
