from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.conf import settings
from django.core.mail import EmailMessage
from django.utils import timezone
from django.urls import reverse
from .models import *



# Create your views here.
@login_required
def home(request):
    return render(request, 'index.html')


# register the user first
def RegisterView(request):
    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        # create flag for error
        user_data_has_error = False


        # validate email and username:
        if User.objects.filter(username = username).exists():
            user_data_has_error = True
            messages.error(request,'Username already exist')

        if User.objects.filter(email=email).exists():
            user_data_has_error=True
            messages.error(request, 'email already exist')

        # validate password length:
        if len(password) <5:
            user_data_has_error = True
            messages.error(request, 'password must be at least 5 characters long')

        # validate password strength:
        if not any(char.isdigit() for char in password):
            user_data_has_error = True
            messages.error(request, 'password must contain at least one digit')

        if user_data_has_error == True:
            return redirect('register')
        else:
            # create a new user if everything is fine:
            new_user = User.objects.create_user(
                username=username,
                password=password,
                first_name=first_name,
                last_name=last_name,
                email=email
            )
            messages.success(request, 'Account created successfully')
            return redirect('login')
    else:
        return render(request, 'register.html')

def LoginView(request):
    if request.method == "POST":
        # Check for incoming form submission and grab user data:
        username = request.POST.get("username")
        password = request.POST.get("password")

        # Authenticate the user details:
        user = authenticate(request=request, username=username, password=password)
        #  check if user is valid
        if user is not None:
            login(request, user)
            return redirect('home')
        else:
            messages.error(request, 'Invalid credentials')
            return redirect('login')
    else:
        # Properly handles a GET request!
        return render(request, 'login.html')

def logoutView(request):
    logout(request)
    return redirect('login')


# email config

def ResetPassword(request, reset_id):

    try:
        password_reset_id = PasswordReset.objects.get(reset_id=reset_id)

        if request.method == "POST":
            password = request.POST.get('password')
            confirm_password = request.POST.get('confirm_password')

            passwords_have_error = False

            if password != confirm_password:
                passwords_have_error = True
                messages.error(request, 'Passwords do not match')

            if len(password) < 5:
                passwords_have_error = True
                messages.error(request, 'Password must be at least 5 characters long')

            expiration_time = password_reset_id.created_when + timezone.timedelta(minutes=10)

            if timezone.now() > expiration_time:
                passwords_have_error = True
                messages.error(request, 'Reset link has expired')

                password_reset_id.delete()

            if not passwords_have_error:
                user = password_reset_id.user
                user.set_password(password)
                user.save()

                password_reset_id.delete()

                messages.success(request, 'Password reset. Proceed to login')
                return redirect('login')
            else:
                # redirect back to password reset page and display errors
                return redirect('reset-password', reset_id=reset_id)

    
    except PasswordReset.DoesNotExist:
        
        # redirect to forgot password page if code does not exist
        messages.error(request, 'Invalid reset id')
        return redirect('forgot-password')

    return render(request, 'reset_password.html')


def ForgotPasswordView(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            user = User.objects.get(email=email)
            # Create the reset token
            password_reset = PasswordReset.objects.create(user=user)
            
            # Send the email
            reset_url = request.build_absolute_uri(reverse('reset-password', kwargs={'reset_id': password_reset.reset_id}))
            subject = 'Password Reset Request'
            message = f"Hi {user.username},\n\nPlease click the link below to reset your password:\n\n{reset_url}\n\nThis link will expire in 10 minutes."
            
            email_msg = EmailMessage(
                subject=subject,
                body=message,
                from_email=settings.EMAIL_HOST_USER,
                to=[email]
            )
            email_msg.send(fail_silently=False)
            
            return redirect('password-reset-sent', reset_id=password_reset.reset_id)
            
        except User.DoesNotExist:
            messages.error(request, 'No user found with this email address')
            return redirect('forgot-password')
            
    return render(request, 'forgot_password.html')


def PasswordResetSent(request, reset_id):
    # This view just renders a confirmation page, or it can be identical to the others
    return render(request, 'password_reset_sent.html')