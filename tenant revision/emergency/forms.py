from django import forms
from .models import EmergencyReport

class EmergencyReportForm(forms.ModelForm):
    class Meta:
        model = EmergencyReport
        fields = ['emergency_type', 'description', 'location_details']
        widgets = {
            'emergency_type': forms.Select(attrs={
                'class': 'form-control form-control-lg',
                'required': True
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Describe the emergency situation in detail...',
                'required': True
            }),
            'location_details': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., Kitchen stove, Bathroom outlet, Living room...',
                'required': True
            }),
        }
