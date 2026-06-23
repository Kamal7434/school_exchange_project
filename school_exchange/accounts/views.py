# accounts/views.py
from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, UpdateView, FormView
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from .forms import UserRegisterForm, UserLoginForm, UserProfileForm
from .models import User

class RegisterView(CreateView):
    model = User
    form_class = UserRegisterForm
    template_name = 'accounts/register.html'
    # success_url n'est plus utilisé car on redirige manuellement
    success_url = reverse_lazy('dashboard')   # fallback (non atteint normalement)

    def form_valid(self, form):
        # Sauvegarde de l'utilisateur
        user = form.save()
        # Connexion automatique
        login(self.request, user)
        messages.success(self.request, f"Bienvenue {user.first_name} ! Votre compte a été créé avec succès.")
        # Redirection vers le dashboard
        return redirect('dashboard')


class LoginView(FormView):
    form_class = UserLoginForm
    template_name = 'accounts/login.html'

    def form_valid(self, form):
        user = form.get_user()
        login(self.request, user)
        messages.success(self.request, f"Bienvenue {user.first_name} !")
        return redirect('dashboard')

    def form_invalid(self, form):
        messages.error(self.request, "Nom d'utilisateur ou mot de passe incorrect.")
        return super().form_invalid(form)


def logout_view(request):
    logout(request)
    messages.info(request, "Vous avez été déconnecté.")
    return redirect('home')


@method_decorator(login_required, name='dispatch')
class ProfileUpdateView(UpdateView):
    model = User
    form_class = UserProfileForm
    template_name = 'accounts/profile.html'
    success_url = reverse_lazy('profile')

    def get_object(self, queryset=None):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Profil mis à jour avec succès.")
        return super().form_valid(form)