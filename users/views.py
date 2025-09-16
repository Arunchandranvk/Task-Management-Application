from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.contrib.auth import authenticate
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework import generics
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .serializers import TaskSerializer, TaskCompletionSerializer, TaskReportSerializer
from core.models import Task
from rest_framework_simplejwt.authentication import JWTAuthentication 
from rest_framework.exceptions import PermissionDenied
# Create your views here.

class UserLoginView(APIView):
    """
    Login view - Users
    Handles authentication and validates user roles
    """

    def post(self, request):
        """
        Handle login requests with username and password.
        Validates user role and active status.
        """
        username = request.data.get('username')
        password = request.data.get('password')
        print(username,password)
        # Validate input fields
        if not username or not password:
            return Response({
                'error': 'Username and password are required',
                'fields': ['username', 'password']
            }, status=status.HTTP_400_BAD_REQUEST)
        
        # Authenticate user
        user = authenticate(username=username, password=password)
        
        if not user:
            return Response({
                'error': 'Invalid credentials. Please check your username and password.'
            }, status=status.HTTP_401_UNAUTHORIZED)

        # Check if user is active
        if not user.is_active:
            return Response({
                'error': 'Your account is inactive. Please contact the administrator.'
            }, status=status.HTTP_401_UNAUTHORIZED)
        
        # Update user's last login time
        user.last_login = timezone.now()
        user.save()

        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        # Return success response with user details and tokens
        return Response({
            'status': 'success',
            'message': f'Welcome back, {user.full_name}!',
            'tokens': {
                'refresh': str(refresh),
                'access': str(refresh.access_token)
            },
            'user': {
                'uid': str(user.uid),
                'username': user.username,
                'full_name': user.full_name,
                'email': user.email,
                'role': user.role,
                'is_active': user.is_active,
                'is_superuser': user.is_superuser,
                'last_login': user.last_login.isoformat() if user.last_login else None
            }
        }, status=status.HTTP_200_OK)
    



class UserTaskListAPI(generics.ListAPIView):
    """
    API endpoint that allows users to view their assigned tasks.
    """
    serializer_class = TaskSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """
        This view returns a list of all tasks
        for the currently authenticated user.
        """
        user = self.request.user
        return Task.objects.filter(assigned_to=user).order_by('-created_at')


class TaskUpdateAPI(generics.UpdateAPIView):
    """
    API endpoint that allows users to update their assigned tasks.
    Specifically handles task completion with required completion report and worked hours.
    """
    serializer_class = TaskCompletionSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'
    
    def get_queryset(self):
        """
        Users can only update tasks assigned to them
        """
        return Task.objects.filter(assigned_to=self.request.user)
    
    def update(self, request, *args, **kwargs):
        task = self.get_object()
        
        # Additional validation for task completion
        if request.data.get('status') == 'completed':
            if task.status == 'completed':
                return Response({
                    'error': 'Task is already marked as completed.'
                }, status=status.HTTP_400_BAD_REQUEST)
        
        serializer = self.get_serializer(task, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response({
                'status': 'success',
                'message': f'Task has been updated successfully',
                'task': TaskSerializer(task).data
            })
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class TaskReportView(generics.RetrieveAPIView):
    """
    API endpoint that allows admins and superadmins to view completion reports for tasks.
    Only available for completed tasks.
    """
    serializer_class = TaskReportSerializer
    authentication_classes = [JWTAuthentication]
    permission_classes = [IsAuthenticated]
    lookup_field = 'id'
    
    def get_queryset(self):
        return Task.objects.filter(status='completed')
    
    def check_permissions(self, request):
        super().check_permissions(request)
        if request.user.role not in ['superadmin', 'admin']:
            raise PermissionDenied("Only admins and superadmins can view task reports.")
    
    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            serializer = self.get_serializer(instance)
            
            return Response({
                'status': 'success',
                'task_report': serializer.data,
                'metadata': {
                    'viewed_at': timezone.now().isoformat(),
                    'viewed_by': {
                        'username': request.user.username,
                        'role': request.user.role
                    }
                }
            })
            
        except Task.DoesNotExist:
            return Response({
                'error': 'Task not found or not completed.'
            }, status=status.HTTP_404_NOT_FOUND)

