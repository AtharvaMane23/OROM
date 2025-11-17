# OROM - Oracle Resource & Operations Manager

<div align="center">
  <h3>Enterprise-Grade Project & Employee Management System</h3>
  <p>Track projects, manage teams, and monitor employee performance with powerful analytics</p>
</div>

---

## 🌟 Features

### Dashboard & Analytics
- **Real-time Dashboard**: Visual overview of all projects, tasks, and team metrics
- **Project Progress Tracking**: Monitor completion percentage, BRD points, and task status
- **Performance Analytics**: Comprehensive employee performance metrics and contribution tracking
- **Power BI-like Visualizations**: Interactive charts, graphs, and progress indicators

### Project Management
- **Project Creation & Lifecycle Management**: Full CRUD operations for projects
- **BRD Point Management**: Create, assign, modify, and track Business Requirement Documents
- **Task Allocation**: Break down BRD points into actionable tasks
- **Multi-Project Support**: Manage multiple ERP projects simultaneously
- **Status Tracking**: Planning, In Progress, On Hold, Completed, Cancelled

### Team & Employee Management
- **Team Organization**: Create teams with leads and members
- **Cross-Team Collaboration**: Employees can work across multiple teams
- **Role-Based Access**: Admin, Manager, Team Lead, Developer roles
- **Employee Profiles**: Track employee details, projects, and contributions

### Performance Tracking
- **Employee Accountability**: Track tasks completed, hours logged, and quality ratings
- **Project Contribution History**: View all projects an employee has worked on
- **Performance Metrics**: Tasks completed, bugs fixed, features delivered, LOC
- **Filterable Reports**: Filter by projects, managers, team leads, or time periods

---

## 🛠️ Technology Stack

### Backend
- **Django 3.2** - Python 3.10
- **Django REST Framework** - RESTful API
- **Oracle 12c** - Enterprise database
- **JWT Authentication** - Secure token-based auth
- **CORS Enabled** - Network-accessible API

### Frontend
- **React 18** - Modern UI library
- **Vite** - Next-generation frontend tooling
- **Ant Design 5** - Premium UI component library
- **Recharts** - Data visualization
- **Zustand** - State management
- **Axios** - HTTP client

---

## 📋 Prerequisites

Before you begin, ensure you have the following installed:

- **Python 3.10** or higher
- **Node.js 18** or higher
- **Oracle Database 12c** or higher
- **Oracle Instant Client** (for cx_Oracle)
- **Git**

---

## 🚀 Installation & Setup

### 1. Clone the Repository

```powershell
cd d:\
git clone <repository-url> OROM
cd OROM
```

### 2. Database Setup

#### Create Oracle User and Tablespace

Connect to Oracle as SYSDBA and run:

```sql
-- Connect as SYSDBA
sqlplus sys as sysdba

-- Create tablespace
CREATE TABLESPACE orom_data
DATAFILE 'orom_data01.dbf' SIZE 500M
AUTOEXTEND ON NEXT 100M MAXSIZE 2G;

-- Create user
CREATE USER orom_user IDENTIFIED BY orom_password
DEFAULT TABLESPACE orom_data
TEMPORARY TABLESPACE temp
QUOTA UNLIMITED ON orom_data;

-- Grant privileges
GRANT CONNECT, RESOURCE TO orom_user;
GRANT CREATE SESSION TO orom_user;
GRANT CREATE TABLE TO orom_user;
GRANT CREATE SEQUENCE TO orom_user;
GRANT CREATE TRIGGER TO orom_user;

EXIT;
```

#### Run Schema Creation Script

```powershell
cd database
sqlplus orom_user/orom_password@ORCL @create_schema.sql
```

This creates all tables, sequences, triggers, and sample data.

### 3. Backend Setup

#### Create Virtual Environment

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
```

#### Install Dependencies

```powershell
pip install -r requirements.txt
```

#### Configure Environment

Copy `.env.example` to `.env` and update with your settings:

```powershell
Copy-Item .env.example .env
```

Edit `.env`:

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1,192.168.*.*,10.0.*.*

# Oracle Database Configuration
DB_NAME=ORCL
DB_USER=orom_user
DB_PASSWORD=orom_password
DB_HOST=localhost
DB_PORT=1521

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key-here

# CORS Configuration (for network access)
CORS_ALLOW_ALL_ORIGINS=True
```

#### Run Migrations

```powershell
python manage.py migrate
```

#### Create Superuser

```powershell
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

#### Run Development Server

```powershell
# Local access only
python manage.py runserver

# Network access (accessible from other machines)
python manage.py runserver 0.0.0.0:8000
```

The API will be available at:
- Local: `http://localhost:8000`
- Network: `http://<your-ip>:8000`

### 4. Frontend Setup

Open a new PowerShell window:

```powershell
cd d:\OROM\frontend
```

#### Install Dependencies

```powershell
npm install
```

#### Configure API Endpoint

Create `.env` file:

```powershell
New-Item .env
```

Add the following:

```env
# For local development
VITE_API_URL=http://localhost:8000/api

# For network access (replace with your server IP)
# VITE_API_URL=http://192.168.1.100:8000/api
```

#### Run Development Server

```powershell
# Local access
npm run dev

# Network access (accessible from other machines)
npm run host
```

The frontend will be available at:
- Local: `http://localhost:3000`
- Network: `http://<your-ip>:3000`

---

## 🌐 Network Deployment

To make OROM accessible across your network:

### 1. Find Your IP Address

```powershell
ipconfig
```

Look for your IPv4 address (e.g., 192.168.1.100)

### 2. Update Backend Settings

In `backend/.env`:

```env
ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.100,192.168.*.*
CORS_ALLOW_ALL_ORIGINS=True
```

### 3. Update Frontend Settings

In `frontend/.env`:

```env
VITE_API_URL=http://192.168.1.100:8000/api
```

### 4. Configure Firewall

Allow incoming connections on ports 8000 and 3000:

```powershell
# Backend
New-NetFirewallRule -DisplayName "OROM Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow

# Frontend
New-NetFirewallRule -DisplayName "OROM Frontend" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow
```

### 5. Start Both Servers

```powershell
# Terminal 1 - Backend
cd d:\OROM\backend
.\venv\Scripts\Activate.ps1
python manage.py runserver 0.0.0.0:8000

# Terminal 2 - Frontend
cd d:\OROM\frontend
npm run host
```

### 6. Access from Other Machines

From any machine on the same network:
```
http://192.168.1.100:3000
```

---

## 👤 Default Credentials

After running the schema script, you can log in with:

- **Email**: `admin@orom.com`
- **Password**: `admin123`

> ⚠️ **Important**: Change the default password immediately in production!

---

## 📁 Project Structure

```
OROM/
├── backend/
│   ├── api/
│   │   ├── models.py           # Django models
│   │   ├── serializers.py      # DRF serializers
│   │   ├── views.py            # API views
│   │   ├── urls.py             # API routes
│   │   ├── authentication.py   # JWT auth
│   │   └── admin.py            # Admin interface
│   ├── orom_backend/
│   │   ├── settings.py         # Django settings
│   │   └── urls.py             # Main URL config
│   ├── manage.py               # Django management
│   └── requirements.txt        # Python dependencies
├── frontend/
│   ├── src/
│   │   ├── components/         # Reusable components
│   │   ├── pages/              # Page components
│   │   ├── services/           # API services
│   │   ├── store/              # State management
│   │   ├── App.jsx             # Main app component
│   │   └── main.jsx            # Entry point
│   ├── package.json            # Node dependencies
│   └── vite.config.js          # Vite configuration
└── database/
    └── create_schema.sql       # Oracle schema script
```

---

## 🔌 API Endpoints

### Authentication
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `GET /api/auth/me/` - Get current user

### Dashboard
- `GET /api/dashboard/stats/` - Dashboard statistics
- `GET /api/dashboard/project-progress/` - Project progress data

### Projects
- `GET /api/projects/` - List all projects
- `POST /api/projects/` - Create project
- `GET /api/projects/{id}/` - Get project details
- `PATCH /api/projects/{id}/` - Update project
- `DELETE /api/projects/{id}/` - Delete project
- `GET /api/projects/{id}/detailed_stats/` - Project statistics

### BRD Points
- `GET /api/brd-points/` - List BRD points
- `POST /api/brd-points/` - Create BRD point
- `PATCH /api/brd-points/{id}/` - Update BRD point
- `POST /api/brd-points/{id}/mark_completed/` - Mark as completed

### Tasks
- `GET /api/tasks/` - List tasks
- `POST /api/tasks/` - Create task
- `PATCH /api/tasks/{id}/` - Update task
- `POST /api/tasks/{id}/update_status/` - Update task status

### Employees
- `GET /api/users/` - List employees
- `GET /api/users/{id}/` - Get employee details
- `GET /api/users/{id}/contribution_summary/` - Employee contributions

### Performance
- `GET /api/performance/` - List performance records
- `POST /api/performance/` - Create performance record

---

## 🎨 Features Implemented

✅ **Backend**
- Complete Django REST API
- Oracle 12c integration
- JWT authentication
- Role-based access control
- CORS configuration for network access
- Comprehensive data models
- Admin interface

✅ **Frontend**
- Modern React application
- Ant Design UI components
- Dashboard with visualizations
- Project management interface
- Employee listing and search
- Responsive design
- Network-accessible

✅ **Database**
- Complete schema with 11 tables
- Foreign key relationships
- Indexes for performance
- Auto-increment triggers
- Sample data

---

## 🔜 Future Enhancements

The following features are planned for future releases:

- **Advanced Analytics**: More detailed charts and reports
- **Gantt Charts**: Visual project timelines
- **File Upload**: Attach documents to projects and tasks
- **Notifications**: Real-time updates and alerts
- **Email Integration**: Automated notifications
- **Export Reports**: PDF and Excel export
- **Calendar View**: Task scheduling
- **Time Tracking**: Detailed time logs
- **Comments & Activity Feed**: Collaboration features

---

## 🐛 Troubleshooting

### Oracle Connection Issues

```powershell
# Check Oracle Instant Client
echo $env:PATH

# Test connection
sqlplus orom_user/orom_password@ORCL
```

### Port Already in Use

```powershell
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID)
taskkill /PID <PID> /F
```

### CORS Errors

Ensure backend `.env` has:
```env
CORS_ALLOW_ALL_ORIGINS=True
```

### Virtual Environment Issues

```powershell
# Recreate virtual environment
Remove-Item -Recurse -Force venv
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

---

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review Django/React logs
3. Verify Oracle connectivity
4. Check firewall settings

---

## 📄 License

This project is proprietary software for internal use.

---

## 👏 Acknowledgments

- Django & Django REST Framework teams
- React & Vite teams
- Ant Design team
- Oracle Database
- Open source community

---

<div align="center">
  <strong>Built with ❤️ for efficient project management</strong>
  <br>
  <em>OROM - Oracle Resource & Operations Manager</em>
</div>
