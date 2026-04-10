from django.shortcuts import render, redirect
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.generic import CreateView, View
from django.urls import reverse_lazy
from .forms import RegisterForm, LoginForm
from .models import UserProfile


class RegisterView(CreateView):
    """Vista de registro de nuevos usuarios."""
    form_class = RegisterForm
    template_name = 'accounts/register.html'
    success_url = reverse_lazy('projects:list')

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('projects:list')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save()
        # Crear perfil automáticamente
        UserProfile.objects.create(user=user)
        login(self.request, user)
        messages.success(self.request, f'¡Bienvenido/a, {user.first_name}! Tu cuenta ha sido creada.')
        return redirect(self.success_url)


class LoginView(View):
    """Vista de inicio de sesión."""
    template_name = 'accounts/login.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('projects:list')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = LoginForm(request)
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'¡Bienvenido/a de vuelta, {user.first_name or user.username}!')
            next_url = request.GET.get('next', 'projects:list')
            return redirect(next_url)
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """Vista de cierre de sesión."""
    def post(self, request):
        logout(request)
        messages.info(request, 'Has cerrado sesión correctamente.')
        return redirect('accounts:login')


@login_required
def profile_view(request):
    """Vista del perfil del usuario."""
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'accounts/profile.html', {'profile': profile})
