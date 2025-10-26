from django import forms
from .models import employee

class EmployeeForm(forms.ModelForm):
    class Meta:
        model = employee
        fields = "__all__"
        widgets = {
            'DateOfBirth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'DateOfJoining': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'Password': forms.PasswordInput(attrs={'class': 'form-control'}),
        }
        
class EmployeeLoginForm(forms.Form):
    Fullname = forms.CharField(label="Employee ID or Name", max_length=100)
    password = forms.CharField(widget=forms.PasswordInput)
