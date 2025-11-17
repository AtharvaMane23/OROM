from django.contrib import admin
from .models import (
    User, Team, Project, ProjectAssignment, BRDPoint,
    Task, EmployeePerformance, ActivityLog, Comment
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['email', 'full_name', 'role', 'employee_id', 'is_active']
    list_filter = ['role', 'is_active', 'date_joined']
    search_fields = ['email', 'first_name', 'last_name', 'employee_id']


@admin.register(Team)
class TeamAdmin(admin.ModelAdmin):
    list_display = ['name', 'team_lead', 'member_count', 'is_active', 'created_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ['project_code', 'name', 'status', 'priority', 'manager', 'start_date', 'end_date']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['name', 'project_code', 'description']


@admin.register(ProjectAssignment)
class ProjectAssignmentAdmin(admin.ModelAdmin):
    list_display = ['project', 'employee', 'role_in_project', 'assigned_date']
    list_filter = ['assigned_date']
    search_fields = ['project__name', 'employee__email']


@admin.register(BRDPoint)
class BRDPointAdmin(admin.ModelAdmin):
    list_display = ['requirement_code', 'title', 'project', 'status', 'priority', 'assigned_to']
    list_filter = ['status', 'priority', 'created_at']
    search_fields = ['title', 'requirement_code', 'description']


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ['title', 'project', 'status', 'assigned_to', 'due_date', 'created_at']
    list_filter = ['status', 'created_at', 'due_date']
    search_fields = ['title', 'description']


@admin.register(EmployeePerformance)
class EmployeePerformanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'project', 'period_start', 'period_end', 'quality_rating']
    list_filter = ['period_end', 'quality_rating']
    search_fields = ['employee__email', 'project__name']


@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ['user', 'action', 'entity_type', 'timestamp']
    list_filter = ['action', 'entity_type', 'timestamp']
    search_fields = ['description']


@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['author', 'entity_type', 'entity_id', 'created_at']
    list_filter = ['entity_type', 'created_at']
    search_fields = ['content']
