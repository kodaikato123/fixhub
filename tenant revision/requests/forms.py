from django import forms
from .models import Request

class RequestForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['request_type', 'title', 'description', 'priority']
        widgets = {
            'request_type': forms.Select(attrs={
                'class': 'form-control'
            }),
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Brief title for your request'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Provide detailed description of your request...'
            }),
            'priority': forms.Select(attrs={
                'class': 'form-control'
            }),
        }

class RequestResponseForm(forms.ModelForm):
    class Meta:
        model = Request
        fields = ['status', 'response_message']
        widgets = {
            'status': forms.Select(attrs={
                'class': 'form-control'
            }),
            'response_message': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Provide response message to tenant...'
            }),
        }
        
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['status'].choices = [
            ('approved', 'Approve'),
            ('declined', 'Decline')
        ]
