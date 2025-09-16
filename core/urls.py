from django.urls import path
from .views import (
    CustomLoginView,DashboardView,NoPermissionView,UsersListView,
    AdminsListView,CreateUserView,UpdateUserView,DeleteUserView,
    TaskListView,TaskCreateView,TaskDetailView,TaskUpdateView,
    TaskDeleteView,CompletionReportView,LogoutView
)


urlpatterns = [
    path('',CustomLoginView.as_view(),name='login'),
    path('dashboard/',DashboardView.as_view(),name='admins-dashboard'),
    path('permission-denied/',NoPermissionView.as_view(),name='no-permission'),
    path('users-list/',UsersListView.as_view(),name='users-list'),
    path('admins-list/',AdminsListView.as_view(),name='admins-list'),
    path('users/create/', CreateUserView.as_view(), name='create-user'),
    path('users/<uuid:uid>/update/', UpdateUserView.as_view(), name='update-user'),
    path('users/<uuid:uid>/delete/', DeleteUserView.as_view(), name='delete-user'),
    path('tasks-admin/', TaskListView.as_view(), name='task-list'),
    path('tasks-admin/create/', TaskCreateView.as_view(), name='task-create'),
    path('tasks-admin/<int:pk>/', TaskDetailView.as_view(), name='task-detail'),
    path('tasks-admin/<int:pk>/update/', TaskUpdateView.as_view(), name='task-update'),
    path('tasks-admin/<int:pk>/delete/', TaskDeleteView.as_view(), name='task-delete'),
    path('completion-report/', CompletionReportView.as_view(), name='completion-report'),
    path('logout/', LogoutView.as_view(), name='logout'),  
]