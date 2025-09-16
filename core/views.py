from django.shortcuts import render, get_object_or_404
from django.contrib.auth.views import LoginView
from django.views.generic import TemplateView,CreateView,UpdateView,DeleteView,DetailView,ListView
from django.views import View
from django.utils import timezone
from django.contrib.auth import authenticate
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import User,Task
from .forms import CreateUserForm,UpdateUserForm,TaskCompletionForm,TaskUpdateForm,TaskForm
from .mixins import RoleRequiredMixin
from django import forms
from django.contrib.auth import logout
# Create your views here.


class CustomLoginView(LoginView):
    template_name = "login.html"
    VALID_ROLES = ["superadmin", "admin"]

    def form_valid(self, form):
        user = form.get_user()
        # Check if user's role is valid
        if user.role not in self.VALID_ROLES:
            return redirect('no-permission')
        
        if not user.is_active:
            messages.error(self.request, "Your account is not active. Please contact the administrator.")
            return redirect('login')
            
        messages.success(self.request, "Login successful! Welcome, {}.".format(user.username))
        return super().form_valid(form)

    def form_invalid(self, form):
        messages.error(self.request, "Invalid username or password. Please try again.")
        return super().form_invalid(form)

    def get_success_url(self):
        user = self.request.user
        if user.role in ["superadmin", "admin"]:
            return reverse_lazy("admins-dashboard")
        else:
            return reverse_lazy("no-permission")

class DashboardView(RoleRequiredMixin, View):
    allowed_roles = ['superadmin', 'admin']

    def get(self, request):
        today = timezone.now().date()
        context = {
            'total_tasks': Task.objects.count(),
            'total_users': User.objects.filter(role='user', is_active=True).count(),
            'in_progress_tasks': Task.objects.filter(status='in_progress').count(),
            'completed_today': Task.objects.filter(
                status='completed',
                updated_at__date=today
            ).count(),
        }
        return render(request, "admin-dashboard.html", context)


class NoPermissionView(View):
    def get(self, request):
        return render(request, "no-permission.html")


class NoPermissionView(View):
    def get(self, request):
        return render(request, "no-permission.html")
    
class UsersListView(RoleRequiredMixin, TemplateView):
    allowed_roles = ['superadmin', 'admin']
    template_name = "users-list.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['users'] = User.objects.filter(role='user')
        return context
    
class AdminsListView(RoleRequiredMixin, TemplateView):
    allowed_roles = ['superadmin']
    template_name = "admins-list.html"
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['admins'] = User.objects.filter(role='admin')
        return context

class CreateUserView(RoleRequiredMixin, CreateView):
    allowed_roles = ['superadmin']
    model = User
    form_class = CreateUserForm
    template_name = 'create-user.html'


    def dispatch(self, request, *args, **kwargs):
        if request.user.role != 'superadmin':
            messages.error(request, "You don't have permission to create users.")
            return redirect('no-permission')
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        user = form.save(commit=False)
        user.set_password(form.cleaned_data['password'])
        user.save()
        messages.success(self.request, f"User {user.username} created successfully!")

        if user.role == 'user':
            return redirect('users-list')
        elif user.role == 'admin':
            return redirect('admins-list')
        else:
            return redirect('admins-dashboard')



class UpdateUserView(RoleRequiredMixin, UpdateView):
    allowed_roles = ['superadmin']
    model = User
    form_class = UpdateUserForm
    template_name = 'update-user.html'
    slug_field = 'uid'
    slug_url_kwarg = 'uid'
    success_url = reverse_lazy('users-list')

    def get_success_url(self):
        user = self.object
        if user.role == 'user':
            return reverse_lazy('users-list')
        elif user.role == 'admin':
            return reverse_lazy('admins-list')
        return reverse_lazy('admins-dashboard')

    def form_valid(self, form):
        user = form.save(commit=False)
        if form.cleaned_data['password']:
            user.set_password(form.cleaned_data['password'])
        user.save()
        messages.success(self.request, f"User {user.username} updated successfully!")
        return super().form_valid(form)

class DeleteUserView(RoleRequiredMixin, DeleteView):
    allowed_roles = ['superadmin']
    model = User
    slug_field = 'uid'
    slug_url_kwarg = 'uid'
    template_name = 'confirm-delete-user.html'
    
    def get_success_url(self):
        deleted_role = self.object.role
        if deleted_role == 'user':
            return reverse_lazy('users-list')
        elif deleted_role == 'admin':
            return reverse_lazy('admins-list')
        return reverse_lazy('admins-dashboard')

    def delete(self, request, *args, **kwargs):
        user = self.get_object()
        messages.success(request, f"User {user.username} has been deleted successfully!")
        return super().delete(request, *args, **kwargs)
        


class TaskListView(LoginRequiredMixin, ListView):
    model = Task
    template_name = 'task_list.html'
    context_object_name = 'tasks'

    def get_queryset(self):
        if self.request.user.role in ['superadmin', 'admin']:
            return Task.objects.all()
        return Task.objects.filter(assigned_to=self.request.user)

class TaskCreateView(RoleRequiredMixin, CreateView):
    allowed_roles = ['superadmin', 'admin']
    model = Task
    form_class = TaskForm
    template_name = 'task_form.html'
    success_url = reverse_lazy('task-list')

    def form_valid(self, form):
        form.instance.assigned_by = self.request.user
        messages.success(self.request, "Task created successfully!")
        return super().form_valid(form)

class TaskUpdateView(LoginRequiredMixin, UpdateView):
    model = Task
    form_class = TaskUpdateForm
    template_name = 'task_form.html'
    success_url = reverse_lazy('task-list')

    def get_form_class(self):
        if self.request.user.role in ['superadmin', 'admin']:
            return TaskUpdateForm
        return TaskCompletionForm

    def get_queryset(self):
        if self.request.user.role in ['superadmin', 'admin']:
            return Task.objects.all()
        return Task.objects.filter(assigned_to=self.request.user)

    def form_valid(self, form):
        if isinstance(form, TaskCompletionForm):
            form.instance.status = 'completed'
        messages.success(self.request, "Task updated successfully!")
        return super().form_valid(form)

class TaskDeleteView(RoleRequiredMixin, DeleteView):
    allowed_roles = ['superadmin', 'admin']
    model = Task
    template_name = 'task_confirm_delete.html'
    success_url = reverse_lazy('task-list')

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Task deleted successfully!")
        return super().delete(request, *args, **kwargs)

class TaskDetailView(LoginRequiredMixin, DetailView):
    model = Task
    template_name = 'task_detail.html'
    context_object_name = 'task'

    def get_queryset(self):
        if self.request.user.role in ['superadmin', 'admin']:
            return Task.objects.all()
        return Task.objects.filter(assigned_to=self.request.user)


class CompletionReportView(RoleRequiredMixin, TemplateView):
    allowed_roles = ['superadmin', 'admin']
    template_name = 'completion_report.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        completed_tasks = Task.objects.filter(status='completed').select_related('assigned_to', 'assigned_by')
        
        # Calculate total worked hours
        total_hours = sum(task.worked_hours or 0 for task in completed_tasks)
        
        context.update({
            'completed_tasks': completed_tasks,
            'total_hours': total_hours,
            'total_tasks': completed_tasks.count(),
        })
        return context

class LogoutView(View):
    def get(self, request):
        logout(request)
        messages.info(request, "You have been logged out successfully.")
        return redirect('login') 