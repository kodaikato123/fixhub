from django import forms
from .models import Report

class ReportCreateForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['problem_description', 'image']
        widgets = {
            'problem_description': forms.Textarea(attrs={'rows': 4}),
        }

class ReportUpdateForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ['price', 'status']
        widgets = {
            'price': forms.NumberInput(attrs={
                'step': '0.01',
                'class': 'form-control',
                'placeholder': '0.00'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['price'].label = 'Price'
        self.fields['price'].help_text = 'Enter price amount'
        
        # If price is accepted, make status required and price optional
        if self.instance and self.instance.price_accepted:
            self.fields['price'].required = False
            self.fields['status'].required = True
            self.fields['price'].widget.attrs['readonly'] = True
            self.fields['price'].help_text = 'Price cannot be changed after acceptance'
        else:
            # Before acceptance, price is required but status is optional
            self.fields['price'].required = True
            self.fields['status'].required = False

class CounterOfferForm(forms.ModelForm):
    action = forms.CharField(widget=forms.HiddenInput(), required=False)
    
    class Meta:
        model = Report
        fields = ['counter_offer']
        widgets = {
            'counter_offer': forms.NumberInput(attrs={
                'step': '0.01',
                'class': 'form-control',
                'placeholder': '0.00'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['counter_offer'].label = 'Your Budget'
        self.fields['counter_offer'].help_text = 'Enter your budget amount'

class CounterOfferDeclineForm(forms.Form):
    decline_reason = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Optional reason for declining'
        }),
        help_text='Provide a reason for declining the counter offer (optional)'
    )
    
    def __init__(self, *args, **kwargs):
        self.report = kwargs.pop('report', None)
        super().__init__(*args, **kwargs)
    
    def save(self):
        if self.report:
            # Mark counter offer as declined
            if hasattr(self.report, 'counter_offer_status'):
                self.report.counter_offer_status = 'declined'
            if hasattr(self.report, 'counter_offer_declined'):
                self.report.counter_offer_declined = True
            
            decline_reason = self.cleaned_data.get('decline_reason')
            if decline_reason and hasattr(self.report, 'decline_reason'):
                self.report.decline_reason = decline_reason
            
            self.report.save()
        return self.report
