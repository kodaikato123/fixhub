from django import forms
from .models import Warning, Appeal

class WarningForm(forms.ModelForm):
    class Meta:
        model = Warning
        fields = ['warning_type', 'title', 'description', 'severity']
        widgets = {
            'warning_type': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'severity': forms.Select(choices=[(1, 'Minor'), (2, 'Moderate'), (3, 'Severe')], attrs={'class': 'form-control'}),
        }

class AppealForm(forms.ModelForm):
    class Meta:
        model = Appeal
        fields = ['reason', 'additional_info']
        widgets = {
            'reason': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'additional_info': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
