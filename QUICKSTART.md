# OROM Quick Start Guide

## Initial Setup (First Time Only)

### 1. Database Setup (5 minutes)

```powershell
# Connect to Oracle as SYSDBA
sqlplus sys as sysdba

# Run these commands:
CREATE TABLESPACE orom_data DATAFILE 'orom_data01.dbf' SIZE 500M AUTOEXTEND ON;
CREATE USER orom_user IDENTIFIED BY orom_password DEFAULT TABLESPACE orom_data QUOTA UNLIMITED ON orom_data;
GRANT CONNECT, RESOURCE, CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, CREATE TRIGGER TO orom_user;
EXIT;

# Create schema
cd d:\OROM\database
sqlplus orom_user/orom_password@ORCL @create_schema.sql
```

### 2. Backend Setup (3 minutes)

```powershell
cd d:\OROM\backend

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Setup environment
Copy-Item .env.example .env
# Edit .env with your settings

# Create superuser
python manage.py createsuperuser
```

### 3. Frontend Setup (2 minutes)

```powershell
cd d:\OROM\frontend

# Install dependencies
npm install

# Create .env file
echo "VITE_API_URL=http://localhost:8000/api" > .env
```

---

## Daily Usage

### Start Backend

```powershell
cd d:\OROM\backend
.\venv\Scripts\Activate.ps1
python manage.py runserver 0.0.0.0:8000
```

### Start Frontend (New Terminal)

```powershell
cd d:\OROM\frontend
npm run host
```

### Access Application

- **Local**: http://localhost:3000
- **Network**: http://<your-ip>:3000
- **Login**: admin@orom.com / admin123

---

## Network Access Setup

### Find Your IP

```powershell
ipconfig
# Look for IPv4 Address (e.g., 192.168.1.100)
```

### Update Configuration

**Backend** (`backend/.env`):
```env
ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.100,192.168.*.*
```

**Frontend** (`frontend/.env`):
```env
VITE_API_URL=http://192.168.1.100:8000/api
```

### Allow Firewall

```powershell
New-NetFirewallRule -DisplayName "OROM Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
New-NetFirewallRule -DisplayName "OROM Frontend" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow
```

---

## Common Tasks

### Reset Database

```powershell
cd d:\OROM\database
sqlplus orom_user/orom_password@ORCL @create_schema.sql
```

### Update Dependencies

**Backend**:
```powershell
cd d:\OROM\backend
.\venv\Scripts\Activate.ps1
pip install --upgrade -r requirements.txt
```

**Frontend**:
```powershell
cd d:\OROM\frontend
npm update
```

### View Logs

**Backend**: Check terminal running Django
**Frontend**: Check terminal running Vite
**Browser**: Press F12 for developer console

---

## Troubleshooting

### "Port already in use"

```powershell
# Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### "Cannot connect to database"

```powershell
# Test Oracle connection
sqlplus orom_user/orom_password@ORCL
```

### "Module not found"

```powershell
# Backend
cd d:\OROM\backend
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt

# Frontend
cd d:\OROM\frontend
npm install
```

---

## Default Credentials

- **Email**: admin@orom.com
- **Password**: admin123

⚠️ Change after first login!

---

## Quick Reference

| Task | Command |
|------|---------|
| Start Backend | `cd backend; .\venv\Scripts\Activate.ps1; python manage.py runserver 0.0.0.0:8000` |
| Start Frontend | `cd frontend; npm run host` |
| Create Superuser | `cd backend; .\venv\Scripts\Activate.ps1; python manage.py createsuperuser` |
| Reset DB | `cd database; sqlplus orom_user/orom_password@ORCL @create_schema.sql` |
| View API | http://localhost:8000/api/ |
| Admin Panel | http://localhost:8000/admin/ |
| Application | http://localhost:3000 |

---

For detailed documentation, see README.md
