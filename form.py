from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm
from django.forms import ModelForm
from django import forms
from .models import UserProfile, Skill, Project

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm

class UserRegistrationForm(UserCreationForm):
    email = forms.EmailField()  # Include an email field

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']  # Include username, email, password

    def clean_password2(self):
        # Validate password match
        password1 = self.cleaned_data.get("password1")
        password2 = self.cleaned_data.get("password2")
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError("Passwords do not match.")
        
        return password2


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['name', 'role', 'resume', 'image', 'about_me', 'video']

       
class SkillForm(forms.ModelForm):
    class Meta:
        model = Skill
        fields = ['skill_name', 'skill_percentage']

class ProjectForm(forms.ModelForm):
    class Meta:
        model = Project
        fields = ['project_image', 'project_description', 'github_link']



from django import forms
from .models import Contact

class ContactForm(forms.ModelForm):
    class Meta:
        model = Contact
        fields = ['name', 'email', 'number']
