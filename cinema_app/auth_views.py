from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate
from django.contrib.auth.views import LoginView as BaseLoginView, LogoutView as BaseLogoutView
from django.contrib.auth.views import PasswordChangeView as BasePasswordChangeView
from django.views.generic import CreateView
from django.contrib import messages
from django.urls import reverse_lazy
from .forms import UserRegistrationForm, UserLoginForm
from .models import User

class LoginView(BaseLoginView):
    """Custom login view"""
    form_class = UserLoginForm
    template_name = 'auth/login.html'
    redirect_authenticated_user = True
    
    def form_valid(self, form):
        messages.success(self.request, f'Welcome back, {form.get_user().username}!')
        return super().form_valid(form)
    
    def form_invalid(self, form):
        messages.error(self.request, 'Invalid username or password!')
        return super().form_invalid(form)

class RegisterView(CreateView):
    """User registration view"""
    model = User
    form_class = UserRegistrationForm
    template_name = 'auth/register.html'
    success_url = reverse_lazy('auth:login')
    
    def form_valid(self, form):
        response = super().form_valid(form)
        username = form.cleaned_data.get('username')
        messages.success(self.request, f'Account created for {username}! You can now log in.')
        return response
    
    def form_invalid(self, form):
        messages.error(self.request, 'Please correct the errors below.')
        return super().form_invalid(form)

class LogoutView(BaseLogoutView):
    """Custom logout view"""
    next_page = reverse_lazy('cinema_app:home')
    
    def dispatch(self, request, *args, **kwargs):
        messages.info(request, 'You have been logged out successfully.')
        return super().dispatch(request, *args, **kwargs)

class PasswordChangeView(BasePasswordChangeView):
    """Custom password change view"""
    template_name = 'auth/password_change.html'
    success_url = reverse_lazy('cinema_app:profile')
    
    def form_valid(self, form):
        messages.success(self.request, 'Your password has been changed successfully!')
        return super().form_valid(form)
