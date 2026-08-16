from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.shortcuts import redirect


class ERPLoginRequiredMixin(LoginRequiredMixin):
    """Login required mixin with ERP-specific redirect."""
    login_url = '/auth/login/'

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.warning(request, 'Please log in to access the ERP system.')
            return super().dispatch(request, *args, **kwargs)
        return super().dispatch(request, *args, **kwargs)


class RoleRequiredMixin:
    """Mixin to enforce role-based access on views."""
    required_roles = []

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.is_superuser:
            return super().dispatch(request, *args, **kwargs)
        if self.required_roles:
            user_role = getattr(request.user, 'role', None)
            if user_role not in self.required_roles:
                messages.error(request, 'You do not have permission to access this page.')
                return redirect('core:dashboard')
        return super().dispatch(request, *args, **kwargs)


class PaginationMixin:
    """Standard pagination mixin."""
    paginate_by = 25


class SuccessMessageMixin:
    """Mixin for adding success messages on form submissions."""
    success_message = ''

    def form_valid(self, form):
        response = super().form_valid(form)
        if self.success_message:
            messages.success(self.request, self.success_message)
        return response
