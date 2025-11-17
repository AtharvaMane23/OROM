"""
API Views for OROM
"""

from rest_framework import viewsets, status, filters
from rest_framework.decorators import api_view, permission_classes, action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Count, Sum, Avg, Q
from django.utils import timezone
from datetime import timedelta

from .models import (
    User, Team, Project, ProjectAssignment, BRDPoint,
    Task, EmployeePerformance, ActivityLog, Comment
)
from .serializers import (
    UserSerializer, LoginSerializer, TeamSerializer, ProjectSerializer,
    ProjectAssignmentSerializer, BRDPointSerializer, TaskSerializer,
    EmployeePerformanceSerializer, ActivityLogSerializer, CommentSerializer,
    DashboardStatsSerializer, EmployeeContributionSerializer
)
from .authentication import generate_jwt_token


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """User login endpoint"""
    serializer = LoginSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.validated_data['user']
        token = generate_jwt_token(user)
        user_data = UserSerializer(user).data
        
        return Response({
            'token': token,
            'user': user_data
        }, status=status.HTTP_200_OK)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """User registration endpoint"""
    serializer = UserSerializer(data=request.data)
    if serializer.is_valid():
        user = serializer.save()
        token = generate_jwt_token(user)
        user_data = UserSerializer(user).data
        
        return Response({
            'token': token,
            'user': user_data
        }, status=status.HTTP_201_CREATED)
    
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def current_user_view(request):
    """Get current authenticated user"""
    serializer = UserSerializer(request.user)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_stats_view(request):
    """Get dashboard statistics"""
    
    # Calculate statistics
    total_projects = Project.objects.count()
    active_projects = Project.objects.filter(status='IN_PROGRESS').count()
    completed_projects = Project.objects.filter(status='COMPLETED').count()
    total_employees = User.objects.filter(is_active=True).count()
    
    total_tasks = Task.objects.count()
    completed_tasks = Task.objects.filter(status='COMPLETED').count()
    in_progress_tasks = Task.objects.filter(status='IN_PROGRESS').count()
    
    # Overdue projects
    overdue_projects = Project.objects.filter(
        end_date__lt=timezone.now().date(),
        status__in=['PLANNING', 'IN_PROGRESS']
    ).count()
    
    stats = {
        'total_projects': total_projects,
        'active_projects': active_projects,
        'completed_projects': completed_projects,
        'total_employees': total_employees,
        'total_tasks': total_tasks,
        'completed_tasks': completed_tasks,
        'in_progress_tasks': in_progress_tasks,
        'overdue_projects': overdue_projects,
    }
    
    serializer = DashboardStatsSerializer(stats)
    return Response(serializer.data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def project_progress_view(request):
    """Get project progress data for visualization"""
    
    projects = Project.objects.all().order_by('-created_at')[:10]
    
    project_data = []
    for project in projects:
        project_data.append({
            'id': project.id,
            'name': project.name,
            'project_code': project.project_code,
            'status': project.status,
            'completion_percentage': project.completion_percentage,
            'start_date': project.start_date,
            'end_date': project.end_date,
            'is_overdue': project.is_overdue,
            'brd_count': project.brd_points.count(),
            'completed_brd_count': project.brd_points.filter(status='COMPLETED').count(),
            'task_count': project.tasks.count(),
            'completed_task_count': project.tasks.filter(status='COMPLETED').count(),
        })
    
    return Response(project_data)


class UserViewSet(viewsets.ModelViewSet):
    """ViewSet for User CRUD operations"""
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['role', 'is_active']
    search_fields = ['first_name', 'last_name', 'email', 'employee_id']
    ordering_fields = ['date_joined', 'first_name', 'last_name']
    
    @action(detail=True, methods=['get'])
    def contribution_summary(self, request, pk=None):
        """Get contribution summary for an employee"""
        user = self.get_object()
        
        # Get all projects the user has worked on
        projects = Project.objects.filter(assigned_employees=user).distinct()
        
        # Get performance metrics
        performance_metrics = EmployeePerformance.objects.filter(
            employee=user
        ).aggregate(
            total_tasks=Sum('tasks_completed'),
            total_hours=Sum('total_hours_logged'),
            avg_quality=Avg('quality_rating'),
            total_bugs_fixed=Sum('bugs_fixed'),
            total_features=Sum('features_delivered')
        )
        
        # Get recent projects (last 5)
        recent_projects = projects.order_by('-created_at')[:5]
        
        data = {
            'employee': UserSerializer(user).data,
            'total_projects': projects.count(),
            'total_tasks_completed': performance_metrics['total_tasks'] or 0,
            'total_hours': performance_metrics['total_hours'] or 0,
            'average_quality_rating': performance_metrics['avg_quality'] or 0,
            'total_bugs_fixed': performance_metrics['total_bugs_fixed'] or 0,
            'total_features_delivered': performance_metrics['total_features'] or 0,
            'recent_projects': ProjectSerializer(recent_projects, many=True).data
        }
        
        return Response(data)


class TeamViewSet(viewsets.ModelViewSet):
    """ViewSet for Team CRUD operations"""
    queryset = Team.objects.all()
    serializer_class = TeamSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['is_active', 'team_lead']
    search_fields = ['name', 'description']
    ordering_fields = ['created_at', 'name']


class ProjectViewSet(viewsets.ModelViewSet):
    """ViewSet for Project CRUD operations"""
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'priority', 'manager']
    search_fields = ['name', 'project_code', 'description']
    ordering_fields = ['created_at', 'start_date', 'end_date']
    
    @action(detail=True, methods=['get'])
    def detailed_stats(self, request, pk=None):
        """Get detailed statistics for a project"""
        project = self.get_object()
        
        brd_stats = project.brd_points.aggregate(
            total=Count('id'),
            completed=Count('id', filter=Q(status='COMPLETED')),
            in_progress=Count('id', filter=Q(status='IN_PROGRESS')),
            total_estimated_hours=Sum('estimated_hours'),
            total_actual_hours=Sum('actual_hours')
        )
        
        task_stats = project.tasks.aggregate(
            total=Count('id'),
            completed=Count('id', filter=Q(status='COMPLETED')),
            in_progress=Count('id', filter=Q(status='IN_PROGRESS')),
            blocked=Count('id', filter=Q(status='BLOCKED')),
            total_estimated_hours=Sum('estimated_hours'),
            total_actual_hours=Sum('actual_hours')
        )
        
        employee_count = project.assigned_employees.count()
        team_count = project.teams.count()
        
        data = {
            'project': ProjectSerializer(project).data,
            'brd_statistics': brd_stats,
            'task_statistics': task_stats,
            'employee_count': employee_count,
            'team_count': team_count,
        }
        
        return Response(data)


class ProjectAssignmentViewSet(viewsets.ModelViewSet):
    """ViewSet for ProjectAssignment CRUD operations"""
    queryset = ProjectAssignment.objects.all()
    serializer_class = ProjectAssignmentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['project', 'employee']
    ordering_fields = ['assigned_date']


class BRDPointViewSet(viewsets.ModelViewSet):
    """ViewSet for BRDPoint CRUD operations"""
    queryset = BRDPoint.objects.all()
    serializer_class = BRDPointSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['project', 'status', 'priority', 'assigned_to']
    search_fields = ['title', 'description', 'requirement_code']
    ordering_fields = ['created_at', 'updated_at']
    
    @action(detail=True, methods=['post'])
    def mark_completed(self, request, pk=None):
        """Mark a BRD point as completed"""
        brd_point = self.get_object()
        brd_point.mark_completed()
        
        # Log activity
        ActivityLog.objects.create(
            user=request.user,
            action='COMPLETE',
            entity_type='BRD',
            entity_id=brd_point.id,
            description=f"Marked BRD point '{brd_point.title}' as completed",
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return Response(BRDPointSerializer(brd_point).data)


class TaskViewSet(viewsets.ModelViewSet):
    """ViewSet for Task CRUD operations"""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['project', 'brd_point', 'status', 'assigned_to']
    search_fields = ['title', 'description']
    ordering_fields = ['created_at', 'due_date', 'updated_at']
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update task status"""
        task = self.get_object()
        new_status = request.data.get('status')
        
        if new_status not in dict(Task.STATUS_CHOICES):
            return Response(
                {'error': 'Invalid status'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        old_status = task.status
        task.status = new_status
        
        if new_status == 'COMPLETED':
            task.completed_at = timezone.now()
        
        task.save()
        
        # Log activity
        ActivityLog.objects.create(
            user=request.user,
            action='UPDATE',
            entity_type='TASK',
            entity_id=task.id,
            description=f"Updated task status from {old_status} to {new_status}",
            ip_address=request.META.get('REMOTE_ADDR')
        )
        
        return Response(TaskSerializer(task).data)


class EmployeePerformanceViewSet(viewsets.ModelViewSet):
    """ViewSet for EmployeePerformance CRUD operations"""
    queryset = EmployeePerformance.objects.all()
    serializer_class = EmployeePerformanceSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['employee', 'project']
    ordering_fields = ['period_end', 'quality_rating']


class ActivityLogViewSet(viewsets.ReadOnlyModelViewSet):
    """ViewSet for ActivityLog (read-only)"""
    queryset = ActivityLog.objects.all()
    serializer_class = ActivityLogSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['user', 'action', 'entity_type']
    ordering_fields = ['timestamp']


class CommentViewSet(viewsets.ModelViewSet):
    """ViewSet for Comment CRUD operations"""
    queryset = Comment.objects.all()
    serializer_class = CommentSerializer
    permission_classes = [IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.OrderingFilter]
    filterset_fields = ['entity_type', 'entity_id', 'author']
    ordering_fields = ['created_at']
    
    def perform_create(self, serializer):
        serializer.save(author=self.request.user)
