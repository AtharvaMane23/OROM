"""
Serializers for OROM API
"""

from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import (
    User, Team, Project, ProjectAssignment, BRDPoint, 
    Task, EmployeePerformance, ActivityLog, Comment
)
from .authentication import generate_jwt_token


class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    full_name = serializers.ReadOnlyField()
    password = serializers.CharField(write_only=True, required=False)
    
    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'role', 'employee_id', 'phone', 'profile_picture',
            'date_joined', 'is_active', 'password'
        ]
        read_only_fields = ['id', 'date_joined']
    
    def create(self, validated_data):
        password = validated_data.pop('password', None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        user.save()
        return user
    
    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class LoginSerializer(serializers.Serializer):
    """Serializer for user login"""
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    
    def validate(self, data):
        email = data.get('email')
        password = data.get('password')
        
        if email and password:
            user = authenticate(username=email, password=password)
            if not user:
                raise serializers.ValidationError('Invalid credentials')
            if not user.is_active:
                raise serializers.ValidationError('User account is disabled')
        else:
            raise serializers.ValidationError('Must include email and password')
        
        data['user'] = user
        return data


class TeamSerializer(serializers.ModelSerializer):
    """Serializer for Team model"""
    team_lead_details = UserSerializer(source='team_lead', read_only=True)
    member_details = UserSerializer(source='members', many=True, read_only=True)
    member_count = serializers.ReadOnlyField()
    
    class Meta:
        model = Team
        fields = [
            'id', 'name', 'description', 'team_lead', 'team_lead_details',
            'members', 'member_details', 'member_count', 'created_at',
            'updated_at', 'is_active'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProjectAssignmentSerializer(serializers.ModelSerializer):
    """Serializer for ProjectAssignment model"""
    employee_details = UserSerializer(source='employee', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    
    class Meta:
        model = ProjectAssignment
        fields = [
            'id', 'project', 'project_name', 'employee', 'employee_details',
            'role_in_project', 'assigned_date', 'hours_allocated'
        ]
        read_only_fields = ['id', 'assigned_date']


class BRDPointSerializer(serializers.ModelSerializer):
    """Serializer for BRDPoint model"""
    assigned_to_details = UserSerializer(source='assigned_to', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    task_count = serializers.SerializerMethodField()
    
    class Meta:
        model = BRDPoint
        fields = [
            'id', 'project', 'project_name', 'title', 'description',
            'requirement_code', 'status', 'priority', 'estimated_hours',
            'actual_hours', 'assigned_to', 'assigned_to_details',
            'task_count', 'created_at', 'updated_at', 'completed_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_task_count(self, obj):
        return obj.tasks.count()


class TaskSerializer(serializers.ModelSerializer):
    """Serializer for Task model"""
    assigned_to_details = UserSerializer(source='assigned_to', read_only=True)
    project_name = serializers.CharField(source='project.name', read_only=True)
    brd_title = serializers.CharField(source='brd_point.title', read_only=True)
    
    class Meta:
        model = Task
        fields = [
            'id', 'brd_point', 'brd_title', 'project', 'project_name',
            'title', 'description', 'status', 'assigned_to',
            'assigned_to_details', 'estimated_hours', 'actual_hours',
            'created_at', 'updated_at', 'completed_at', 'due_date'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ProjectSerializer(serializers.ModelSerializer):
    """Serializer for Project model"""
    manager_details = UserSerializer(source='manager', read_only=True)
    team_details = TeamSerializer(source='teams', many=True, read_only=True)
    completion_percentage = serializers.ReadOnlyField()
    is_overdue = serializers.ReadOnlyField()
    brd_point_count = serializers.SerializerMethodField()
    task_count = serializers.SerializerMethodField()
    employee_count = serializers.SerializerMethodField()
    
    class Meta:
        model = Project
        fields = [
            'id', 'name', 'description', 'project_code', 'status',
            'priority', 'manager', 'manager_details', 'teams',
            'team_details', 'start_date', 'end_date', 'budget',
            'completion_percentage', 'is_overdue', 'brd_point_count',
            'task_count', 'employee_count', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_brd_point_count(self, obj):
        return obj.brd_points.count()
    
    def get_task_count(self, obj):
        return obj.tasks.count()
    
    def get_employee_count(self, obj):
        return obj.assigned_employees.count()


class EmployeePerformanceSerializer(serializers.ModelSerializer):
    """Serializer for EmployeePerformance model"""
    employee_details = UserSerializer(source='employee', read_only=True)
    project_details = ProjectSerializer(source='project', read_only=True)
    
    class Meta:
        model = EmployeePerformance
        fields = [
            'id', 'employee', 'employee_details', 'project', 'project_details',
            'tasks_completed', 'tasks_in_progress', 'total_hours_logged',
            'quality_rating', 'lines_of_code', 'bugs_fixed',
            'features_delivered', 'period_start', 'period_end',
            'notes', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class ActivityLogSerializer(serializers.ModelSerializer):
    """Serializer for ActivityLog model"""
    user_details = UserSerializer(source='user', read_only=True)
    
    class Meta:
        model = ActivityLog
        fields = [
            'id', 'user', 'user_details', 'action', 'entity_type',
            'entity_id', 'description', 'timestamp', 'ip_address'
        ]
        read_only_fields = ['id', 'timestamp']


class CommentSerializer(serializers.ModelSerializer):
    """Serializer for Comment model"""
    author_details = UserSerializer(source='author', read_only=True)
    
    class Meta:
        model = Comment
        fields = [
            'id', 'entity_type', 'entity_id', 'author', 'author_details',
            'content', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']


class DashboardStatsSerializer(serializers.Serializer):
    """Serializer for dashboard statistics"""
    total_projects = serializers.IntegerField()
    active_projects = serializers.IntegerField()
    completed_projects = serializers.IntegerField()
    total_employees = serializers.IntegerField()
    total_tasks = serializers.IntegerField()
    completed_tasks = serializers.IntegerField()
    in_progress_tasks = serializers.IntegerField()
    overdue_projects = serializers.IntegerField()


class EmployeeContributionSerializer(serializers.Serializer):
    """Serializer for employee contribution statistics"""
    employee = UserSerializer()
    total_projects = serializers.IntegerField()
    total_tasks_completed = serializers.IntegerField()
    total_hours = serializers.DecimalField(max_digits=10, decimal_places=2)
    average_quality_rating = serializers.DecimalField(max_digits=3, decimal_places=2)
    recent_projects = ProjectSerializer(many=True)
