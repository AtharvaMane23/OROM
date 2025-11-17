# OROM API Documentation

Base URL: `http://localhost:8000/api`

All API requests require authentication except login and register endpoints.

---

## Authentication

### Login
```http
POST /auth/login/
Content-Type: application/json

{
  "email": "admin@orom.com",
  "password": "admin123"
}
```

**Response**:
```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "user": {
    "id": 1,
    "email": "admin@orom.com",
    "first_name": "System",
    "last_name": "Administrator",
    "full_name": "System Administrator",
    "role": "ADMIN",
    "employee_id": "EMP001"
  }
}
```

### Register
```http
POST /auth/register/
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword",
  "first_name": "John",
  "last_name": "Doe",
  "employee_id": "EMP002",
  "role": "DEVELOPER"
}
```

### Get Current User
```http
GET /auth/me/
Authorization: Bearer <token>
```

---

## Dashboard

### Get Dashboard Statistics
```http
GET /dashboard/stats/
Authorization: Bearer <token>
```

**Response**:
```json
{
  "total_projects": 15,
  "active_projects": 8,
  "completed_projects": 5,
  "total_employees": 50,
  "total_tasks": 250,
  "completed_tasks": 180,
  "in_progress_tasks": 45,
  "overdue_projects": 2
}
```

### Get Project Progress
```http
GET /dashboard/project-progress/
Authorization: Bearer <token>
```

**Response**: Array of project progress data with completion percentages.

---

## Projects

### List All Projects
```http
GET /projects/
Authorization: Bearer <token>

Query Parameters:
- status: PLANNING|IN_PROGRESS|ON_HOLD|COMPLETED|CANCELLED
- priority: LOW|MEDIUM|HIGH|CRITICAL
- manager: <user_id>
- search: <search_text>
- page: <page_number>
```

**Response**:
```json
{
  "count": 15,
  "next": "http://localhost:8000/api/projects/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "ERP Implementation Phase 1",
      "description": "Initial ERP system setup",
      "project_code": "ERP-2024-001",
      "status": "IN_PROGRESS",
      "priority": "HIGH",
      "manager": 2,
      "manager_details": {
        "id": 2,
        "full_name": "Jane Smith",
        "role": "MANAGER"
      },
      "start_date": "2024-01-15",
      "end_date": "2024-06-30",
      "budget": "150000.00",
      "completion_percentage": 45.5,
      "is_overdue": false,
      "brd_point_count": 20,
      "task_count": 85,
      "employee_count": 12,
      "created_at": "2024-01-10T10:00:00Z"
    }
  ]
}
```

### Create Project
```http
POST /projects/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "New ERP Module",
  "project_code": "ERP-2024-002",
  "description": "Implementation of inventory module",
  "status": "PLANNING",
  "priority": "HIGH",
  "manager": 2,
  "start_date": "2024-02-01",
  "end_date": "2024-08-31",
  "budget": 200000
}
```

### Get Project Details
```http
GET /projects/{id}/
Authorization: Bearer <token>
```

### Update Project
```http
PATCH /projects/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "IN_PROGRESS",
  "priority": "CRITICAL"
}
```

### Delete Project
```http
DELETE /projects/{id}/
Authorization: Bearer <token>
```

### Get Project Detailed Statistics
```http
GET /projects/{id}/detailed_stats/
Authorization: Bearer <token>
```

**Response**:
```json
{
  "project": { /* project details */ },
  "brd_statistics": {
    "total": 20,
    "completed": 12,
    "in_progress": 6,
    "total_estimated_hours": 500.0,
    "total_actual_hours": 320.5
  },
  "task_statistics": {
    "total": 85,
    "completed": 60,
    "in_progress": 20,
    "blocked": 2,
    "total_estimated_hours": 1200.0,
    "total_actual_hours": 850.0
  },
  "employee_count": 12,
  "team_count": 3
}
```

---

## BRD Points

### List BRD Points
```http
GET /brd-points/
Authorization: Bearer <token>

Query Parameters:
- project: <project_id>
- status: PENDING|IN_PROGRESS|COMPLETED|REJECTED
- priority: LOW|MEDIUM|HIGH|CRITICAL
- assigned_to: <user_id>
```

### Create BRD Point
```http
POST /brd-points/
Authorization: Bearer <token>
Content-Type: application/json

{
  "project": 1,
  "title": "User Authentication Module",
  "description": "Implement secure user authentication with JWT",
  "requirement_code": "REQ-001",
  "status": "PENDING",
  "priority": "HIGH",
  "estimated_hours": 40.0,
  "assigned_to": 5
}
```

### Update BRD Point
```http
PATCH /brd-points/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "IN_PROGRESS",
  "actual_hours": 25.5
}
```

### Mark BRD Point as Completed
```http
POST /brd-points/{id}/mark_completed/
Authorization: Bearer <token>
```

---

## Tasks

### List Tasks
```http
GET /tasks/
Authorization: Bearer <token>

Query Parameters:
- project: <project_id>
- brd_point: <brd_point_id>
- status: TODO|IN_PROGRESS|REVIEW|COMPLETED|BLOCKED
- assigned_to: <user_id>
```

### Create Task
```http
POST /tasks/
Authorization: Bearer <token>
Content-Type: application/json

{
  "brd_point": 1,
  "project": 1,
  "title": "Design database schema",
  "description": "Create ER diagram and table structures",
  "status": "TODO",
  "assigned_to": 8,
  "estimated_hours": 8.0,
  "due_date": "2024-02-15"
}
```

### Update Task Status
```http
POST /tasks/{id}/update_status/
Authorization: Bearer <token>
Content-Type: application/json

{
  "status": "COMPLETED"
}
```

---

## Employees (Users)

### List Employees
```http
GET /users/
Authorization: Bearer <token>

Query Parameters:
- role: ADMIN|MANAGER|TEAM_LEAD|DEVELOPER
- is_active: true|false
- search: <search_text>
```

### Get Employee Details
```http
GET /users/{id}/
Authorization: Bearer <token>
```

### Get Employee Contribution Summary
```http
GET /users/{id}/contribution_summary/
Authorization: Bearer <token>
```

**Response**:
```json
{
  "employee": {
    "id": 5,
    "full_name": "John Developer",
    "email": "john@orom.com",
    "role": "DEVELOPER"
  },
  "total_projects": 8,
  "total_tasks_completed": 145,
  "total_hours": 1250.5,
  "average_quality_rating": 4.5,
  "total_bugs_fixed": 32,
  "total_features_delivered": 18,
  "recent_projects": [
    /* array of recent projects */
  ]
}
```

### Create Employee
```http
POST /users/
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "newuser@orom.com",
  "password": "securepassword",
  "first_name": "Alice",
  "last_name": "Developer",
  "employee_id": "EMP050",
  "role": "DEVELOPER",
  "phone": "+1234567890"
}
```

### Update Employee
```http
PATCH /users/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "phone": "+0987654321",
  "role": "TEAM_LEAD"
}
```

---

## Teams

### List Teams
```http
GET /teams/
Authorization: Bearer <token>

Query Parameters:
- is_active: true|false
- team_lead: <user_id>
```

### Create Team
```http
POST /teams/
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Backend Development Team",
  "description": "Responsible for API and database development",
  "team_lead": 3,
  "members": [5, 8, 12, 15],
  "is_active": true
}
```

### Update Team
```http
PATCH /teams/{id}/
Authorization: Bearer <token>
Content-Type: application/json

{
  "members": [5, 8, 12, 15, 20]
}
```

---

## Performance

### List Performance Records
```http
GET /performance/
Authorization: Bearer <token>

Query Parameters:
- employee: <user_id>
- project: <project_id>
```

### Create Performance Record
```http
POST /performance/
Authorization: Bearer <token>
Content-Type: application/json

{
  "employee": 5,
  "project": 1,
  "tasks_completed": 25,
  "tasks_in_progress": 3,
  "total_hours_logged": 180.5,
  "quality_rating": 4.5,
  "bugs_fixed": 8,
  "features_delivered": 5,
  "period_start": "2024-01-01",
  "period_end": "2024-01-31",
  "notes": "Excellent performance this month"
}
```

---

## Project Assignments

### Assign Employee to Project
```http
POST /project-assignments/
Authorization: Bearer <token>
Content-Type: application/json

{
  "project": 1,
  "employee": 8,
  "role_in_project": "Backend Developer",
  "hours_allocated": 160.0
}
```

### List Project Assignments
```http
GET /project-assignments/
Authorization: Bearer <token>

Query Parameters:
- project: <project_id>
- employee: <user_id>
```

---

## Comments

### Create Comment
```http
POST /comments/
Authorization: Bearer <token>
Content-Type: application/json

{
  "entity_type": "TASK",
  "entity_id": 15,
  "content": "Great progress on this task!"
}
```

### List Comments
```http
GET /comments/
Authorization: Bearer <token>

Query Parameters:
- entity_type: PROJECT|BRD|TASK
- entity_id: <id>
- author: <user_id>
```

---

## Activity Logs

### List Activity Logs
```http
GET /activity-logs/
Authorization: Bearer <token>

Query Parameters:
- user: <user_id>
- action: CREATE|UPDATE|DELETE|ASSIGN|COMPLETE
- entity_type: <entity_type>
```

**Response**:
```json
{
  "count": 150,
  "results": [
    {
      "id": 1,
      "user": 2,
      "user_details": {
        "full_name": "Jane Manager"
      },
      "action": "CREATE",
      "entity_type": "PROJECT",
      "entity_id": 5,
      "description": "Created project 'New ERP Module'",
      "timestamp": "2024-01-15T14:30:00Z",
      "ip_address": "192.168.1.100"
    }
  ]
}
```

---

## Error Responses

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 403 Forbidden
```json
{
  "detail": "You do not have permission to perform this action."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error occurred."
}
```

---

## Filtering, Searching, and Ordering

Most list endpoints support:

**Filtering**:
```http
GET /projects/?status=IN_PROGRESS&priority=HIGH
```

**Searching**:
```http
GET /projects/?search=ERP
```

**Ordering**:
```http
GET /projects/?ordering=-created_at
GET /projects/?ordering=name
```

**Pagination**:
```http
GET /projects/?page=2&page_size=20
```

---

## Rate Limiting

- **Anonymous**: 100 requests per hour
- **Authenticated**: 1000 requests per hour

---

## Webhooks (Future Feature)

Subscribe to events:
- Project created/updated
- Task completed
- BRD point completed
- Performance report generated

---

## Best Practices

1. **Always use HTTPS in production**
2. **Store tokens securely** (not in localStorage for production)
3. **Implement token refresh** for long sessions
4. **Handle errors gracefully**
5. **Use pagination** for large datasets
6. **Cache responses** when appropriate
7. **Validate input** on client side
8. **Log API errors** for debugging

---

## Example Client Code

### JavaScript/Axios
```javascript
import axios from 'axios';

const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Add auth token
api.interceptors.request.use(config => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Login
const login = async (email, password) => {
  const response = await api.post('/auth/login/', { email, password });
  localStorage.setItem('token', response.data.token);
  return response.data;
};

// Get projects
const getProjects = async () => {
  const response = await api.get('/projects/');
  return response.data;
};
```

### Python/Requests
```python
import requests

BASE_URL = 'http://localhost:8000/api'

class OromAPI:
    def __init__(self):
        self.session = requests.Session()
        self.token = None
    
    def login(self, email, password):
        response = self.session.post(
            f'{BASE_URL}/auth/login/',
            json={'email': email, 'password': password}
        )
        self.token = response.json()['token']
        self.session.headers.update({
            'Authorization': f'Bearer {self.token}'
        })
        return response.json()
    
    def get_projects(self):
        response = self.session.get(f'{BASE_URL}/projects/')
        return response.json()
```

---

## Version History

- v1.0.0 - Initial API release

---

For more information, visit the [main documentation](README.md).
