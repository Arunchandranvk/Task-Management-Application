from django import forms
from .models import User, Task
from django.utils import timezone


class CreateUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput())
    confirm_password = forms.CharField(widget=forms.PasswordInput())

    class Meta:
        model = User
        fields = ['username', 'full_name', 'email', 'role', 'password']
        widgets = {
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'role': forms.Select(choices=[
                ('user', 'User'),
                ('admin', 'Admin'),
            ], attrs={'class': 'form-select'})
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password != confirm_password:
            raise forms.ValidationError(
                "Password and Confirm Password do not match"
            )
        return cleaned_data
    

class UpdateUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(), required=False,
                             help_text="Leave empty to keep current password")
    confirm_password = forms.CharField(widget=forms.PasswordInput(), required=False)

    class Meta:
        model = User
        fields = ['username', 'full_name', 'email', 'role', 'is_active']
        widgets = {
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'role': forms.Select(choices=[
                ('user', 'User'),
                ('admin', 'Admin'),
            ], attrs={'class': 'form-select'})
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")
        if password and password != confirm_password:
            raise forms.ValidationError(
                "Password and Confirm Password do not match"
            )
        return cleaned_data


class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'due_date']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter task description'
            }),
            'assigned_to': forms.Select(attrs={
                'class': 'form-select'
            }),
            'due_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            })
        }

    def clean_due_date(self):
        due_date = self.cleaned_data.get('due_date')
        if due_date and due_date < timezone.now():
            raise forms.ValidationError("Due date cannot be in the past.")
        return due_date

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show regular users in assigned_to dropdown
        self.fields['assigned_to'].queryset = User.objects.filter(role='user')


class TaskUpdateForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'assigned_to', 'due_date', 'status', 'completion_report', 'worked_hours']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter task title'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter task description'
            }),
            'assigned_to': forms.Select(attrs={
                'class': 'form-select'
            }),
            'due_date': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
            'status': forms.Select(attrs={
                'class': 'form-select',
                'onchange': 'toggleCompletionFields(this)'
            }),
            'completion_report': forms.Textarea(attrs={
                'class': 'form-control completion-field',
                'rows': 4,
                'placeholder': 'Enter completion report with details of work done, challenges faced, etc.'
            }),
            'worked_hours': forms.NumberInput(attrs={
                'class': 'form-control completion-field',
                'step': '0.5',
                'min': '0.5',
                'placeholder': 'Enter total hours worked on this task'
            })
        }

    def clean(self):
        cleaned_data = super().clean()
        status = cleaned_data.get('status')
        completion_report = cleaned_data.get('completion_report')
        worked_hours = cleaned_data.get('worked_hours')

        if status == 'completed':
            if not completion_report:
                raise forms.ValidationError({
                    'completion_report': 'Completion report is required when marking a task as completed.'
                })
            if not worked_hours:
                raise forms.ValidationError({
                    'worked_hours': 'Total worked hours must be specified when marking a task as completed.'
                })
            if worked_hours <= 0:
                raise forms.ValidationError({
                    'worked_hours': 'Worked hours must be greater than 0.'
                })

        return cleaned_data

    def clean_due_date(self):
        due_date = self.cleaned_data.get('due_date')
        if due_date and due_date < timezone.now():
            raise forms.ValidationError("Due date cannot be in the past.")
        return due_date

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show regular users in assigned_to dropdown
        self.fields['assigned_to'].queryset = User.objects.filter(role='user')
        
        # Make completion fields optional by default but required when status is 'completed'
        self.fields['completion_report'].required = False
        self.fields['worked_hours'].required = False


class TaskCompletionForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['completion_report', 'worked_hours', 'status']
        widgets = {
            'completion_report': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Enter completion report'
            }),
            'worked_hours': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.5',
                'min': '0',
                'placeholder': 'Enter hours worked'
            }),
            'status': forms.HiddenInput()
        }

    def clean_worked_hours(self):
        hours = self.cleaned_data.get('worked_hours')
        if hours is not None and hours <= 0:
            raise forms.ValidationError("Worked hours must be greater than 0.")
        return hours