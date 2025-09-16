from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from django.core.validators import  EmailValidator
import uuid
# Create your models here.


class UserManager(BaseUserManager):
    """
    Custom user manager to handle user creation and authentication.
    """
    def create_user(self, username, password=None, **extra_fields):
        """
        Creates and saves a new user with the given username and password.
        """
        if not username:
            raise ValueError('The Username field must be set')
        user = self.model(username=username, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        """
        Creates and saves a superuser with the given username and password.
        """
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('role','superadmin')
        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')
            
        return self.create_user(username, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Custom user model with role-based permissions and phone authentication.
    """
    uid = models.UUIDField(
        default=uuid.uuid4, 
        editable=False, 
        unique=True, 
        db_index=True,
        verbose_name="UID"
    )
    username = models.CharField(max_length=60, unique=True, blank=False, null=False)
    full_name = models.CharField(max_length=60, blank=False, null=False)
    email = models.EmailField(max_length=200, unique=True, validators=[EmailValidator()])
                              
    ROLE_CHOICES = (
        ("superadmin", "SuperAdmin"),
        ("admin", "Admin"),
        ("user", "User"),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="user")
    is_active = models.BooleanField(default=True, db_index=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    last_login = models.DateTimeField(verbose_name="Last Login", null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    objects = UserManager()

    USERNAME_FIELD = 'username'
    REQUIRED_FIELDS = ['full_name','email','role']  

    def is_superadmin(self):
        return self.role == "superadmin"

    def is_admin(self):
        return self.role == "admin"

    def is_user(self):
        return self.role == "user"

    def __str__(self):
        return f"{self.full_name} - {self.email}"
  
    class Meta:
        verbose_name = "User"
        verbose_name_plural = "Users"
        ordering = ['full_name']


class Task(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed')
    )
    title = models.CharField(max_length=200)
    description = models.TextField()
    assigned_to = models.ForeignKey(User,on_delete=models.CASCADE,related_name='assigned_tasks')
    assigned_by = models.ForeignKey(User,on_delete=models.CASCADE,related_name='created_tasks')
    due_date = models.DateTimeField()
    status = models.CharField(max_length=20,choices=STATUS_CHOICES,default='pending')
    completion_report = models.TextField(blank=True, null=True)
    worked_hours = models.DecimalField(max_digits=5,decimal_places=2,null=True,blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ['-due_date']
        verbose_name = "Task"
        verbose_name_plural = "Tasks"

