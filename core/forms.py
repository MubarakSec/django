from django import forms
from django.contrib.auth import get_user_model

from .models import Department, Designation, Employee, Leave, LeaveType

User = get_user_model()


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['short_name', 'name']
        widgets = {
            'short_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input Department Short Name',
            }),
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input Department Name',
            }),
        }


class DesignationForm(forms.ModelForm):
    class Meta:
        model = Designation
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input Designation',
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input Description',
            }),
        }


class LeaveTypeForm(forms.ModelForm):
    class Meta:
        model = LeaveType
        fields = ['name', 'description', 'days_allowed']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input leave type',
            }),
            'description': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input Description',
            }),
            'days_allowed': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Input days allowed',
                'min': 1,
            }),
        }


class EmployeeForm(forms.ModelForm):
    class Meta:
        model = Employee
        fields = [
            'emp_id', 'gender', 'first_name', 'middle_name', 'last_name',
            'age', 'email', 'contact', 'department', 'designation', 'status',
        ]
        widgets = {
            'emp_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'id number'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'first name'}),
            'middle_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'middle name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'last name'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'age', 'min': 1}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'contact'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'designation': forms.Select(attrs={'class': 'form-select'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
        }


class LeaveForm(forms.ModelForm):
    class Meta:
        model = Leave
        fields = ['employee', 'leave_type', 'from_date', 'to_date', 'reason']
        widgets = {
            'employee': forms.Select(attrs={'class': 'form-select'}),
            'leave_type': forms.Select(attrs={'class': 'form-select'}),
            'from_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'to_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'placeholder': 'Why do you need this leave?',
                'rows': 3,
            }),
        }

    def clean(self):
        cleaned_data = super().clean()
        from_date = cleaned_data.get('from_date')
        to_date = cleaned_data.get('to_date')
        if from_date and to_date and to_date < from_date:
            self.add_error('to_date', 'To date cannot be before the from date.')
        return cleaned_data


class UserForm(forms.ModelForm):
    CATEGORY_CHOICES = [('Admin', 'Admin'), ('Staff', 'Staff')]

    password = forms.CharField(
        required=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'password',
            'autocomplete': 'new-password',
        }),
    )
    category = forms.ChoiceField(
        choices=CATEGORY_CHOICES,
        widget=forms.Select(attrs={'class': 'form-select'}),
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username', 'is_active']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'last name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def __init__(self, *args, actor=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.actor = actor
        if self.instance.pk:
            self.fields['password'].help_text = 'Leave blank to keep the current password.'
            self.fields['category'].initial = 'Admin' if self.instance.is_superuser else 'Staff'
            if actor and actor.pk == self.instance.pk:
                # Don't let users lock themselves out.
                self.fields['is_active'].disabled = True
                if self.instance.is_superuser:
                    self.fields['category'].disabled = True
        else:
            self.fields['password'].required = True
            self.fields['category'].initial = 'Staff'
            self.fields['is_active'].initial = True

    def clean_email(self):
        email = self.cleaned_data['email']
        if not email:
            return email
        existing = User.objects.filter(email__iexact=email)
        if self.instance.pk:
            existing = existing.exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email

    def save(self, commit=True):
        user = super().save(commit=False)
        password = self.cleaned_data.get('password')
        if password:
            user.set_password(password)
        category = self.cleaned_data.get('category')
        if category:
            user.is_superuser = category == 'Admin'
            user.is_staff = category == 'Admin'
        if commit:
            user.save()
        return user


class ProfileForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'username']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'first name'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'last name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'username'}),
        }

    def clean_email(self):
        email = self.cleaned_data['email']
        if not email:
            return email
        existing = User.objects.filter(email__iexact=email).exclude(pk=self.instance.pk)
        if existing.exists():
            raise forms.ValidationError('A user with this email already exists.')
        return email
