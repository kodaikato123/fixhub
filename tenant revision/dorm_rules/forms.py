from django import forms
from .models import DormRule

class DormRuleForm(forms.ModelForm):
    class Meta:
        model = DormRule
        fields = ['title', 'description']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Rule title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Rule description'}),
        }
