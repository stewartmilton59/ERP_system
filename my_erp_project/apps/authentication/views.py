from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views import View
from django.views.generic import TemplateView, ListView, CreateView, UpdateView
from django.urls import reverse_lazy
from django.contrib.auth import get_user_model
from apps.core.mixins import ERPLoginRequiredMixin, RoleRequiredMixin

User = get_user_model()


class LoginView(View):
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('core:dashboard')
        return render(request, 'auth/login.html')
    
    def post(self, request):
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        
        if user is not None and user.is_active:
            login(request, user)
            user.last_login_ip = self._get_client_ip(request)
            user.last_login = timezone.now()
            user.save(update_fields=['last_login_ip', 'last_login'])
            
            from apps.core.models import AuditLog
            AuditLog.objects.create(
                actor=user, action='LOGIN', model_name='User',
                object_id=str(user.pk), ip_address=user.last_login_ip,
                user_agent=request.META.get('HTTP_USER_AGENT', '')
            )
            
            messages.success(request, f'Welcome back, {user.get_full_name() or user.username}!')
            return redirect('core:dashboard')
        
        messages.error(request, 'Invalid username or password.')
        return render(request, 'auth/login.html')
    
    def _get_client_ip(self, request):
        x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
        return x_forwarded.split(',')[0] if x_forwarded else request.META.get('REMOTE_ADDR')


from django.utils import timezone


class LogoutView(View):
    def get(self, request):
        if request.user.is_authenticated:
            from apps.core.models import AuditLog
            AuditLog.objects.create(
                actor=request.user, action='LOGOUT', model_name='User',
                object_id=str(request.user.pk),
                ip_address=request.META.get('REMOTE_ADDR'),
            )
            logout(request)
        return redirect('auth:login')


class UserListView(ERPLoginRequiredMixin, RoleRequiredMixin, ListView):
    model = User
    template_name = 'auth/user_list.html'
    context_object_name = 'users'
    paginate_by = 25
    required_roles = ['ADMIN', 'MANAGER']


class UserCreateView(ERPLoginRequiredMixin, RoleRequiredMixin, CreateView):
    model = User
    template_name = 'auth/user_form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'role', 'phone', 'branch']
    success_url = reverse_lazy('auth:user_list')
    required_roles = ['ADMIN']
    
    def form_valid(self, form):
        response = super().form_valid(form)
        password = self.request.POST.get('password', '')
        if password:
            self.object.set_password(password)
            self.object.save()
        messages.success(self.request, f'User {self.object.username} created successfully.')
        return response


class UserUpdateView(ERPLoginRequiredMixin, RoleRequiredMixin, UpdateView):
    model = User
    template_name = 'auth/user_form.html'
    fields = ['username', 'first_name', 'last_name', 'email', 'role', 'phone', 'branch', 'is_active_employee']
    success_url = reverse_lazy('auth:user_list')
    required_roles = ['ADMIN']
    
    def form_valid(self, form):
        response = super().form_valid(form)
        messages.success(self.request, f'User {self.object.username} updated successfully.')
        return response


class ProfileView(ERPLoginRequiredMixin, View):
    def get(self, request):
        return render(request, 'auth/profile.html', {'user': request.user})
