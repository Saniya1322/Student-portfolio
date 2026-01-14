from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from .form import UserRegistrationForm
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import logout

# Register View
def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Account created successfully!')
            return redirect('login')
        else:
            messages.error(request, 'Error creating account. Please try again.')
    else:
        form = UserRegistrationForm()

    return render(request, 'register.html', {'form': form})


# Login View
def user_login(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['pass']
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('create_profile')  # Redirect to the profile creation page
        else:
            messages.error(request, 'Invalid username or password')

    return render(request, 'login.html')


# Profile Creation View (Only accessible to logged-in users)
@login_required
def create_profile(request):
    return render(request, 'create_profile.html')


# Logout View
def user_logout(request):
    logout(request)
    return redirect('home')

from django.shortcuts import render
from django.shortcuts import render, redirect
from .models import UserProfile

def home(request):
    user_profile = None
    if request.user.is_authenticated:
        try:
            user_profile = UserProfile.objects.get(user=request.user)  # Access the profile
        except UserProfile.DoesNotExist:
            # If no profile exists, redirect to profile creation page
            return redirect('create_profile')
    
    return render(request, 'home.html', {'user_profile': user_profile})


from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .form import UserProfileForm, SkillForm, ProjectForm, ContactForm
from .models import UserProfile, Skill, Project, Contact

@login_required
def create_profile(request):
    # Check if the user already has a profile
    try:
        user_profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        user_profile = None

    # If the profile already exists, redirect or update it
    if user_profile:
        # Optionally, you can provide a message that the profile already exists
        return redirect('portfolio', user_id=request.user.id)

    if request.method == 'POST':
        # Initialize the form instances
        user_profile_form = UserProfileForm(request.POST, request.FILES)
        skills_forms = [SkillForm(request.POST, prefix=str(i)) for i in range(3)]  # Allow up to  3skills
        projects_forms = [ProjectForm(request.POST, request.FILES, prefix=str(i)) for i in range(3)]  # Up to 3 projects
        contact_forms = [ContactForm(request.POST)]  # Assuming only one contact form

        if user_profile_form.is_valid():
            # Create the user profile
            user_profile = user_profile_form.save(commit=False)
            user_profile.user = request.user  # Associate with the logged-in user
            user_profile.save()

            # Save skills
            for form in skills_forms:
                if form.is_valid():
                    skill = form.save(commit=False)
                    skill.user_profile = user_profile
                    skill.save()

            # Save projects
            for form in projects_forms:
                if form.is_valid():
                    project = form.save(commit=False)
                    project.user_profile = user_profile
                    project.save()

            # Save contact message (if any)
            for contact_form in contact_forms:
                if contact_form.is_valid():
                    contact = contact_form.save(commit=False)
                    contact.user_profile = user_profile  # Link to user profile
                    contact.save()

            return redirect('portfolio', user_id=request.user.id)


    else:
        # For GET request, create empty forms
        user_profile_form = UserProfileForm()
        skills_forms = [SkillForm(prefix=str(i)) for i in range(3)]
        projects_forms = [ProjectForm(prefix=str(i)) for i in range(3)]
        contact_forms = [ContactForm()]

    return render(request, 'create_profile.html', {
        'user_profile_form': user_profile_form,
        'skills_forms': skills_forms,
        'projects_forms': projects_forms,
        'contact_forms': contact_forms
    })

def display_portfolio(request, user_id):
    try:
        user_profile = UserProfile.objects.get(user_id=user_id)
        skills = Skill.objects.filter(user_profile=user_profile)
        projects = Project.objects.filter(user_profile=user_profile)
        contacts = Contact.objects.filter(user_profile=user_profile)
    except UserProfile.DoesNotExist:
        user_profile = None
        skills = []
        projects = []
        contacts = []

   
    context = {
        'user_profile': user_profile,
        'skills': skills,
        'projects': projects,
        'contacts': contacts,
    }
    
      # Debugging line to check the context
    
    return render(request, 'portfolio.html', context)


from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from .models import UserProfile, Skill, Project, Contact
from .form import UserProfileForm, SkillForm, ProjectForm, ContactForm

@login_required
def update_profile(request, user_id):
    user_profile = get_object_or_404(UserProfile, id=user_id)

    if request.method == 'POST':
        # Initialize the user profile form with POST data and files
        user_profile_form = UserProfileForm(request.POST, request.FILES, instance=user_profile)
        
        # Initialize forms for each skill, project, and contact
        skill_forms = [SkillForm(request.POST, prefix=f'skill_{i}', instance=skill) for i, skill in enumerate(user_profile.skill_set.all())]
        project_forms = [ProjectForm(request.POST, request.FILES, prefix=f'project_{i}', instance=project) for i, project in enumerate(user_profile.project_set.all())]
        contact_forms = [ContactForm(request.POST, prefix=f'contact_{i}', instance=contact) for i, contact in enumerate(user_profile.contacts.all())]

        # Check if all forms are valid
        if user_profile_form.is_valid() and all(form.is_valid() for form in skill_forms + project_forms + contact_forms):
            # Save the user profile form
            user_profile_form.save()

            # Save each skill, project, and contact form if valid
            for form in skill_forms:
                form.save()

            for form in project_forms:
                form.save()

            for form in contact_forms:
                form.save()
            return redirect('home')
    else:
        # Initialize the forms for rendering when it's a GET request
        user_profile_form = UserProfileForm(instance=user_profile)
        skill_forms = [SkillForm(prefix=f'skill_{i}', instance=skill) for i, skill in enumerate(user_profile.skill_set.all())]
        project_forms = [ProjectForm(prefix=f'project_{i}', instance=project) for i, project in enumerate(user_profile.project_set.all())]
        contact_forms = [ContactForm(prefix=f'contact_{i}', instance=contact) for i, contact in enumerate(user_profile.contacts.all())]

    return render(request, 'update_profile.html', {
        'user_profile_form': user_profile_form,
        'skill_forms': skill_forms,
        'project_forms': project_forms,
        'contact_forms': contact_forms,
        'user_profile': user_profile,
    })



# views.py
from django.contrib.auth import views as auth_views
from django.shortcuts import render
from django.contrib.auth.forms import PasswordResetForm

# Custom Password Reset View
class CustomPasswordResetView(auth_views.PasswordResetView):
    template_name = 'password_reset_form.html'  # Custom template for password reset form
    email_template_name = 'password_reset_email.html'  # Custom template for the email body
    subject_template_name = 'password_reset_subject.txt'  # Custom subject for email
    success_url = '/password_reset/done/'  # Redirect after successfully submitting the form

# Custom Password Reset Done View
class CustomPasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = 'password_reset_done.html'  # Custom template for reset done page

# Custom Password Reset Confirm View
class CustomPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = 'password_reset_confirm.html'  # Custom template for password reset confirmation page

# Custom Password Reset Complete View
class CustomPasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = 'password_reset_complete.html'  # Custom template for reset complete page



from django.core.mail import EmailMessage
from django.template.loader import render_to_string

def send_password_reset_email(user, uidb64, token):
    subject = "Password Reset Instructions"
    
    # Create the HTML message content using the template
    html_message = render_to_string('password_reset_email.html', {
        'user': user,
        'uid': uidb64,
        'token': token,
        'protocol': 'http',  # Use 'https' if you're using HTTPS
        'domain': '127.0.0.1:8000',  # Change to your domain in production
    })
    
    # The plain text version is optional but can help ensure the email works well in all email clients
    plain_message = 'This is a plain-text version of the email.'
    
    # Create email object
    email = EmailMessage(
        subject,
        plain_message,  # Plain text version
        'projectbtech752@gmail.com',  # From email address
        [user.email],  # Recipient email
    )
    
    # Attach HTML content as an alternative
    email.attach_alternative(html_message, "text/html")
    
    # Send the email
    email.send()
