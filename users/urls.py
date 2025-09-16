from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import UserLoginView, UserTaskListAPI, TaskUpdateAPI, TaskReportView

urlpatterns = [
    path('login/', UserLoginView.as_view(), name='user-login'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),
    path('tasks/',UserTaskListAPI.as_view(), name='api-user-tasks'),
    path('tasks/<int:id>/update/',TaskUpdateAPI.as_view(), name='api-task-update'),
    path('tasks/<int:id>/report/',TaskReportView.as_view(), name='api-task-report'),
]