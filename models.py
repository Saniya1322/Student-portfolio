from django.db import models

# Create your models here.
from django.db import models
from django.contrib.auth.models import User

# Create your models here.

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, unique=True)
    name = models.CharField(max_length=100)
    about_me = models.TextField()
    image = models.ImageField(upload_to='profile_images/', blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    video = models.FileField(upload_to='videos/', blank=True, null=True)
    role = models.CharField(max_length=100, blank=True, null=True)  # New field

    def __str__(self):
        return self.user.username


class Skill(models.Model):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    skill_name = models.CharField(max_length=100)
    skill_percentage = models.IntegerField()

    def __str__(self):
        return f"{self.skill_name} ({self.skill_percentage}%)"

class Project(models.Model):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE)
    project_image = models.ImageField(upload_to='projects/')
    project_description = models.TextField()
    github_link = models.URLField()

    def __str__(self):
        return f"Project {self.id}"
    

class Contact(models.Model):
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='contacts', null=True)
    name = models.CharField(max_length=40)
    email = models.CharField(max_length=40)
    number = models.CharField(max_length=13)

    def __str__(self):
        return f"Contact from {self.name} ({self.email})"
