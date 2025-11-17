# OROM Installation Checklist

Use this checklist to ensure proper installation of OROM.

---

## Prerequisites Checklist

- [ ] **Python 3.10+** installed
  - Run: `python --version`
  - Should show: Python 3.10.x or higher

- [ ] **Node.js 18+** installed
  - Run: `node --version`
  - Should show: v18.x.x or higher

- [ ] **Oracle Database 12c+** installed and running
  - Run: `sqlplus / as sysdba`
  - Should connect successfully

- [ ] **Oracle Instant Client** installed (for cx_Oracle)
  - Environment variable `ORACLE_HOME` set
  - Client libraries in PATH

- [ ] **Git** installed (optional, for version control)
  - Run: `git --version`

---

## Database Setup Checklist

- [ ] **Connect to Oracle as SYSDBA**
  ```powershell
  sqlplus sys as sysdba
  ```

- [ ] **Create tablespace**
  ```sql
  CREATE TABLESPACE orom_data
  DATAFILE 'orom_data01.dbf' SIZE 500M
  AUTOEXTEND ON NEXT 100M MAXSIZE 2G;
  ```

- [ ] **Create user**
  ```sql
  CREATE USER orom_user IDENTIFIED BY orom_password
  DEFAULT TABLESPACE orom_data
  QUOTA UNLIMITED ON orom_data;
  ```

- [ ] **Grant privileges**
  ```sql
  GRANT CONNECT, RESOURCE TO orom_user;
  GRANT CREATE SESSION TO orom_user;
  GRANT CREATE TABLE TO orom_user;
  GRANT CREATE SEQUENCE TO orom_user;
  GRANT CREATE TRIGGER TO orom_user;
  ```

- [ ] **Exit SYSDBA**
  ```sql
  EXIT;
  ```

- [ ] **Run schema script**
  ```powershell
  cd d:\OROM\database
  sqlplus orom_user/orom_password@ORCL @create_schema.sql
  ```

- [ ] **Verify tables created**
  ```sql
  SELECT COUNT(*) FROM user_tables;
  -- Should show 11 tables
  ```

---

## Backend Setup Checklist

- [ ] **Navigate to backend directory**
  ```powershell
  cd d:\OROM\backend
  ```

- [ ] **Run setup script** (Automated)
  ```powershell
  .\setup.ps1
  ```
  
  OR **Manual setup**:

- [ ] **Create virtual environment**
  ```powershell
  python -m venv venv
  ```

- [ ] **Activate virtual environment**
  ```powershell
  .\venv\Scripts\Activate.ps1
  ```

- [ ] **Upgrade pip**
  ```powershell
  python -m pip install --upgrade pip
  ```

- [ ] **Install dependencies**
  ```powershell
  pip install -r requirements.txt
  ```

- [ ] **Create .env file**
  ```powershell
  Copy-Item .env.example .env
  ```

- [ ] **Edit .env file** with your settings
  - DB_NAME (your Oracle SID/Service Name)
  - DB_USER (orom_user)
  - DB_PASSWORD (your password)
  - DB_HOST (localhost or server IP)
  - DB_PORT (1521)
  - SECRET_KEY (generate a strong key)
  - JWT_SECRET_KEY (generate a strong key)

- [ ] **Test database connection**
  ```powershell
  python manage.py check
  ```

- [ ] **Run migrations** (if needed)
  ```powershell
  python manage.py migrate
  ```

- [ ] **Create superuser**
  ```powershell
  python manage.py createsuperuser
  ```
  - Enter email, password, first name, last name, employee ID

- [ ] **Collect static files**
  ```powershell
  python manage.py collectstatic
  ```

- [ ] **Test server startup**
  ```powershell
  python manage.py runserver
  ```
  - Should start without errors
  - Press Ctrl+C to stop

---

## Frontend Setup Checklist

- [ ] **Navigate to frontend directory**
  ```powershell
  cd d:\OROM\frontend
  ```

- [ ] **Run setup script** (Automated)
  ```powershell
  .\setup.ps1
  ```
  
  OR **Manual setup**:

- [ ] **Install dependencies**
  ```powershell
  npm install
  ```

- [ ] **Create .env file**
  ```powershell
  echo "VITE_API_URL=http://localhost:8000/api" > .env
  ```

- [ ] **Test build**
  ```powershell
  npm run build
  ```
  - Should complete without errors

---

## Running the Application

- [ ] **Start Backend** (Terminal 1)
  ```powershell
  cd d:\OROM\backend
  .\venv\Scripts\Activate.ps1
  python manage.py runserver 0.0.0.0:8000
  ```
  - Should show: "Starting development server at http://0.0.0.0:8000/"

- [ ] **Start Frontend** (Terminal 2)
  ```powershell
  cd d:\OROM\frontend
  npm run host
  ```
  - Should show: "Local: http://localhost:3000/"
  - Should show: "Network: http://<your-ip>:3000/"

- [ ] **Access application** in browser
  - Go to: http://localhost:3000
  - Should see login page

- [ ] **Test login**
  - Email: admin@orom.com
  - Password: admin123
  - OR use your created superuser credentials

- [ ] **Verify dashboard loads**
  - Should see dashboard with statistics
  - Charts should render

- [ ] **Test API**
  - Go to: http://localhost:8000/api/
  - Should see API root

- [ ] **Test admin panel**
  - Go to: http://localhost:8000/admin/
  - Should see Django admin login

---

## Network Access Setup (Optional)

- [ ] **Find your IP address**
  ```powershell
  ipconfig
  ```
  - Note your IPv4 address (e.g., 192.168.1.100)

- [ ] **Update backend .env**
  ```env
  ALLOWED_HOSTS=localhost,127.0.0.1,192.168.1.100,192.168.*.*
  ```

- [ ] **Update frontend .env**
  ```env
  VITE_API_URL=http://192.168.1.100:8000/api
  ```

- [ ] **Configure Windows Firewall**
  ```powershell
  New-NetFirewallRule -DisplayName "OROM Backend" -Direction Inbound -LocalPort 8000 -Protocol TCP -Action Allow
  New-NetFirewallRule -DisplayName "OROM Frontend" -Direction Inbound -LocalPort 3000 -Protocol TCP -Action Allow
  ```

- [ ] **Restart both servers**

- [ ] **Test from another computer**
  - Go to: http://192.168.1.100:3000
  - Should see login page

---

## Verification Checklist

- [ ] **Backend API responds**
  - Test: http://localhost:8000/api/

- [ ] **Database queries work**
  - Login should fetch user from database

- [ ] **Frontend loads**
  - No console errors in browser (F12)

- [ ] **Authentication works**
  - Can log in and log out

- [ ] **Dashboard displays data**
  - Statistics show correct numbers
  - Charts render

- [ ] **CRUD operations work**
  - Can create a new project
  - Can view project list
  - Can edit a project
  - Can delete a project

- [ ] **Search and filters work**
  - Search projects by name
  - Filter by status

- [ ] **Navigation works**
  - All menu items accessible
  - Routing works correctly

---

## Troubleshooting Checklist

### If backend won't start:

- [ ] Check virtual environment is activated
- [ ] Verify .env file exists and has correct values
- [ ] Test Oracle connection: `sqlplus orom_user/password@ORCL`
- [ ] Check if port 8000 is already in use
- [ ] Review error messages in terminal
- [ ] Check Django logs

### If frontend won't start:

- [ ] Verify node_modules exists (run `npm install`)
- [ ] Check .env file has correct API URL
- [ ] Clear npm cache: `npm cache clean --force`
- [ ] Delete node_modules and reinstall: `rm -rf node_modules; npm install`
- [ ] Check if port 3000 is already in use

### If database connection fails:

- [ ] Verify Oracle service is running
- [ ] Test connection with SQL*Plus
- [ ] Check TNS configuration
- [ ] Verify user credentials in .env
- [ ] Check Oracle Instant Client installation
- [ ] Verify ORACLE_HOME environment variable

### If API returns errors:

- [ ] Check backend terminal for error messages
- [ ] Verify JWT token is being sent
- [ ] Check CORS settings in backend
- [ ] Test API directly with Postman/curl
- [ ] Check database for data

### If frontend shows blank page:

- [ ] Check browser console (F12) for errors
- [ ] Verify API URL in .env is correct
- [ ] Check if backend is running
- [ ] Clear browser cache
- [ ] Try incognito/private browsing mode

---

## Post-Installation Tasks

- [ ] **Change default passwords**
  - Change admin@orom.com password
  - Update .env SECRET_KEY and JWT_SECRET_KEY

- [ ] **Create test data**
  - Add a few projects
  - Add some employees
  - Create teams
  - Add BRD points and tasks

- [ ] **Set up backups**
  - Database backup schedule
  - Configuration files backup

- [ ] **Document customizations**
  - Note any changes you make
  - Keep track of custom requirements

- [ ] **Train users**
  - Show team how to use the system
  - Create user guides if needed

---

## Success Criteria

✅ **Installation is successful when:**

1. Backend server starts without errors
2. Frontend loads in browser
3. Can log in with credentials
4. Dashboard shows statistics
5. Can create and view projects
6. Can navigate all pages
7. Database queries work
8. API endpoints respond correctly
9. Network access works (if configured)
10. No critical errors in logs

---

## Quick Reference

| Component | Default Location | Check Command |
|-----------|-----------------|---------------|
| Backend | http://localhost:8000 | `curl http://localhost:8000/api/` |
| Frontend | http://localhost:3000 | Open in browser |
| Database | localhost:1521 | `sqlplus orom_user/password@ORCL` |
| Admin Panel | http://localhost:8000/admin | Open in browser |

---

## Support Resources

- **README.md** - Full documentation
- **QUICKSTART.md** - Quick setup guide
- **API_DOCUMENTATION.md** - API reference
- **DEPLOYMENT.md** - Production deployment
- **PROJECT_SUMMARY.md** - Project overview

---

## Notes

- Keep this checklist for future reference
- Mark items as you complete them
- If you encounter issues, document the solution
- Update this checklist with any additional steps you discover

---

**Installation Date**: _____________

**Installed By**: _____________

**Server/Machine**: _____________

**Notes**: 
_______________________________________
_______________________________________
_______________________________________
