# mixins.py
from django.shortcuts import redirect
from django.contrib import messages

class RoleRequiredMixin:
    allowed_roles = []  # Example: ['superadmin']

    def dispatch(self, request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, "Please login first.")
            return redirect('login')

        if request.user.role not in self.allowed_roles:
            messages.error(request, "You do not have permission to access this page.")
            return redirect('no-permission')


        return super().dispatch(request, *args, **kwargs)
