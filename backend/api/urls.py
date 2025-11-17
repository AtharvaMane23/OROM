"""
URL configuration for OROM API
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')
router.register(r'teams', views.TeamViewSet, basename='team')
router.register(r'projects', views.ProjectViewSet, basename='project')
router.register(r'project-assignments', views.ProjectAssignmentViewSet, basename='project-assignment')
router.register(r'brd-points', views.BRDPointViewSet, basename='brd-point')
router.register(r'tasks', views.TaskViewSet, basename='task')
router.register(r'performance', views.EmployeePerformanceViewSet, basename='performance')
router.register(r'activity-logs', views.ActivityLogViewSet, basename='activity-log')
router.register(r'comments', views.CommentViewSet, basename='comment')

urlpatterns = [
    path('auth/login/', views.login_view, name='login'),
    path('auth/register/', views.register_view, name='register'),
    path('auth/me/', views.current_user_view, name='current-user'),
    path('dashboard/stats/', views.dashboard_stats_view, name='dashboard-stats'),
    path('dashboard/project-progress/', views.project_progress_view, name='project-progress'),
    path('', include(router.urls)),
]
