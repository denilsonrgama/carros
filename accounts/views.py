from django.shortcuts import render, redirect
from django.contrib.auth.views import LoginView, LogoutView
from .forms import UserForm, CustomLoginForm
from django.urls import reverse_lazy
from django.contrib import messages
from django.contrib.auth import logout


# ===================== REGISTRO =====================
def register_view(request):
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "✅ Conta criada com sucesso! Agora você pode fazer login.")
            return redirect('login')
        else:
            messages.error(request, "❌ Erro ao criar conta. Verifique os campos abaixo.")
    else:
        form = UserForm()

    return render(request, 'register.html', {'form': form})


# ===================== LOGIN =====================
class CustomLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = CustomLoginForm

    def form_valid(self, form):
        user = form.get_user()
        messages.success(self.request, f"👋 Bem-vindo, {user.first_name or user.username}!")
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "❌ Usuário ou senha incorretos.")
        return super().form_invalid(form)

    def get_success_url(self):
        return reverse_lazy('cars')


# ===================== LOGOUT =====================
class CustomLogoutView(LogoutView):
    next_page = reverse_lazy('login')

    def dispatch(self, request, *args, **kwargs):
        messages.info(request, "🔒 Você saiu com segurança. Até logo!")
        return super().dispatch(request, *args, **kwargs)
