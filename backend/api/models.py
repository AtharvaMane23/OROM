"""
OROM - Oracle Resource & Operations Manager
Django Models for Project Management System
"""

from django.db import models
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from django.core.validators import MinValueValidator, MaxValueValidator


class UserManager(BaseUserManager):
    """Custom user manager for OROM"""
    
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('The Email field must be set')
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('role', 'ADMIN')

        if extra_fields.get('is_staff') is not True:
            raise ValueError('Superuser must have is_staff=True.')
        if extra_fields.get('is_superuser') is not True:
            raise ValueError('Superuser must have is_superuser=True.')

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom User model for OROM"""
    
    ROLE_CHOICES = [
        ('ADMIN', 'Administrator'),
        ('MANAGER', 'Manager'),
        ('TEAM_LEAD', 'Team Lead'),
        ('DEVELOPER', 'Developer'),
    ]
    
    email = models.EmailField(unique=True, max_length=255)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='DEVELOPER')
    employee_id = models.CharField(max_length=50, unique=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    date_joined = models.DateTimeField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    
    objects = UserManager()
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name', 'employee_id']
    
    class Meta:
        db_table = 'users'
        ordering = ['-date_joined']
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.email})"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Team(models.Model):
    """Team model for organizing employees"""
    
    name = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)
    team_lead = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='led_teams',
        limit_choices_to={'role__in': ['TEAM_LEAD', 'MANAGER', 'ADMIN']}
    )
    members = models.ManyToManyField(User, related_name='teams', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'teams'
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    @property
    def member_count(self):
        return self.members.count()


class Project(models.Model):
    """Project model for tracking ERP projects"""
    
    STATUS_CHOICES = [
        ('PLANNING', 'Planning'),
        ('IN_PROGRESS', 'In Progress'),
        ('ON_HOLD', 'On Hold'),
        ('COMPLETED', 'Completed'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    PRIORITY_CHOICES = [
        ('LOW', 'Low'),
        ('MEDIUM', 'Medium'),
        ('HIGH', 'High'),
        ('CRITICAL', 'Critical'),
    ]
    
    name = models.CharField(max_length=300, unique=True)
    description = models.TextField()
    project_code = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PLANNING')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='MEDIUM')
    
    manager = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        related_name='managed_projects',
        limit_choices_to={'role__in': ['MANAGER', 'ADMIN']}
    )
    
    teams = models.ManyToManyField(Team, related_name='projects', blank=True)
    assigned_employees = models.ManyToManyField(
        User, 
        through='ProjectAssignment',
        related_name='assigned_projects'
    )
    
    start_date = models.DateField()
    end_date = models.DateField()
    budget = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'projects'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.project_code} - {self.name}"
    
    @property
    def completion_percentage(self):
        """Calculate project completion based on BRD points and tasks"""
        total_brd_points = self.brd_points.count()
        if total_brd_points == 0:
            return 0
        
        completed_brd_points = self.brd_points.filter(status='COMPLETED').count()
        return round((completed_brd_points / total_brd_points) * 100, 2)
    
    @property
    def is_overdue(self):
        return timezone.now().date() > self.end_date and self.status != 'COMPLETED'


class ProjectAssignment(models.Model):
    """Through model for Project-Employee relationship"""
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE)
    employee = models.ForeignKey(User, on_delete=models.CASCADE)
    role_in_project = models.CharField(max_length=100)
    assigned_date = models.DateTimeField(auto_now_add=True)
    hours_allocated = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    class Meta:
        db_table = 'project_assignments'
        unique_together = ('project', 'employee')
        ordering = ['-assigned_date']
    
    def __str__(self):
        return f"{self.employee.full_name} - {self.project.name} ({self.role_in_project})"


class BRDPoint(models.Model):
    """Business Requirement Document points for each project"""
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('IN_PROGRESS', 'In Progress'),
        ('COMPLETED', 'Completed'),
        ('REJECTED', 'Rejected'),
    ]
    
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='brd_points')
    title = models.CharField(max_length=500)
    description = models.TextField()
    requirement_code = models.CharField(max_length=50, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    priority = models.CharField(max_length=20, choices=Project.PRIORITY_CHOICES, default='MEDIUM')
    
    estimated_hours = models.DecimalField(max_digits=6, decimal_places=2)
    actual_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    assigned_to = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='assigned_brd_points'
    )
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        db_table = 'brd_points'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.requirement_code} - {self.title}"
    
    def mark_completed(self):
        self.status = 'COMPLETED'
        self.completed_at = timezone.now()
        self.save()


class Task(models.Model):
    """Task model for breaking down BRD points into smaller tasks"""
    
    STATUS_CHOICES = [
        ('TODO', 'To Do'),
        ('IN_PROGRESS', 'In Progress'),
        ('REVIEW', 'In Review'),
        ('COMPLETED', 'Completed'),
        ('BLOCKED', 'Blocked'),
    ]
    
    brd_point = models.ForeignKey(BRDPoint, on_delete=models.CASCADE, related_name='tasks')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=500)
    description = models.TextField(blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='TODO')
    
    assigned_to = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        related_name='assigned_tasks'
    )
    
    estimated_hours = models.DecimalField(max_digits=6, decimal_places=2)
    actual_hours = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    due_date = models.DateField(null=True, blank=True)
    
    class Meta:
        db_table = 'tasks'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.project.project_code}"


class EmployeePerformance(models.Model):
    """Track employee performance metrics"""
    
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='performance_records')
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='performance_records')
    
    # Performance metrics
    tasks_completed = models.IntegerField(default=0)
    tasks_in_progress = models.IntegerField(default=0)
    total_hours_logged = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    quality_rating = models.DecimalField(
        max_digits=3, 
        decimal_places=2, 
        validators=[MinValueValidator(0), MaxValueValidator(5)],
        default=0
    )
    
    # Contribution tracking
    lines_of_code = models.IntegerField(default=0, blank=True, null=True)
    bugs_fixed = models.IntegerField(default=0)
    features_delivered = models.IntegerField(default=0)
    
    # Time tracking
    period_start = models.DateField()
    period_end = models.DateField()
    
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'employee_performance'
        ordering = ['-period_end']
        unique_together = ('employee', 'project', 'period_start', 'period_end')
    
    def __str__(self):
        return f"{self.employee.full_name} - {self.project.name} ({self.period_start} to {self.period_end})"


class ActivityLog(models.Model):
    """Activity log for tracking all system activities"""
    
    ACTION_CHOICES = [
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('ASSIGN', 'Assign'),
        ('COMPLETE', 'Complete'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='activities')
    action = models.CharField(max_length=20, choices=ACTION_CHOICES)
    entity_type = models.CharField(max_length=50)  # Project, Task, BRD, etc.
    entity_id = models.IntegerField()
    description = models.TextField()
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    
    class Meta:
        db_table = 'activity_logs'
        ordering = ['-timestamp']
    
    def __str__(self):
        return f"{self.user} - {self.action} - {self.entity_type} ({self.timestamp})"


class Comment(models.Model):
    """Comments on projects, BRD points, and tasks"""
    
    ENTITY_TYPE_CHOICES = [
        ('PROJECT', 'Project'),
        ('BRD', 'BRD Point'),
        ('TASK', 'Task'),
    ]
    
    entity_type = models.CharField(max_length=20, choices=ENTITY_TYPE_CHOICES)
    entity_id = models.IntegerField()
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='comments')
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'comments'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Comment by {self.author.full_name} on {self.entity_type}"
