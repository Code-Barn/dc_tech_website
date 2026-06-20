from django import forms

from .models import IntakeRequest


class IntakeForm(forms.ModelForm):
    class Meta:
        model = IntakeRequest
        fields = ["identity", "email", "telemetry"]
