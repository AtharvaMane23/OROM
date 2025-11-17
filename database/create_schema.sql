-- ============================================
-- OROM (Oracle Resource & Operations Manager)
-- Oracle 12c Database Schema Creation Script
-- ============================================
-- 
-- Prerequisites:
-- 1. Oracle 12c Database installed and running
-- 2. User with CREATE TABLE, CREATE SEQUENCE, CREATE INDEX privileges
-- 3. Sufficient tablespace allocated
--
-- Instructions:
-- 1. Connect to Oracle as a user with sufficient privileges:
--    sqlplus orom_user/orom_password@ORCL
-- 2. Run this script:
--    @create_schema.sql
--
-- ============================================

-- Set session parameters
SET DEFINE OFF;
SET VERIFY OFF;
SET FEEDBACK ON;
SET SERVEROUTPUT ON;

-- Drop existing tables if they exist (for clean reinstall)
BEGIN
   EXECUTE IMMEDIATE 'DROP TABLE comments CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE activity_logs CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE employee_performance CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE tasks CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE brd_points CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE project_assignments CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE teams_members CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE projects_teams CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE projects CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE teams CASCADE CONSTRAINTS';
   EXECUTE IMMEDIATE 'DROP TABLE users CASCADE CONSTRAINTS';
   DBMS_OUTPUT.PUT_LINE('Dropped existing tables');
EXCEPTION
   WHEN OTHERS THEN
      DBMS_OUTPUT.PUT_LINE('No existing tables to drop or error occurred');
END;
/

-- ============================================
-- USERS TABLE
-- ============================================
CREATE TABLE users (
    id NUMBER(19) NOT NULL,
    email VARCHAR2(255) NOT NULL,
    password VARCHAR2(255) NOT NULL,
    first_name VARCHAR2(100) NOT NULL,
    last_name VARCHAR2(100) NOT NULL,
    role VARCHAR2(20) DEFAULT 'DEVELOPER' NOT NULL,
    employee_id VARCHAR2(50) NOT NULL,
    phone VARCHAR2(20),
    profile_picture VARCHAR2(255),
    date_joined TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    is_active NUMBER(1) DEFAULT 1 NOT NULL,
    is_staff NUMBER(1) DEFAULT 0 NOT NULL,
    is_superuser NUMBER(1) DEFAULT 0 NOT NULL,
    last_login TIMESTAMP,
    CONSTRAINT pk_users PRIMARY KEY (id),
    CONSTRAINT uk_users_email UNIQUE (email),
    CONSTRAINT uk_users_employee_id UNIQUE (employee_id),
    CONSTRAINT chk_users_role CHECK (role IN ('ADMIN', 'MANAGER', 'TEAM_LEAD', 'DEVELOPER')),
    CONSTRAINT chk_users_is_active CHECK (is_active IN (0, 1)),
    CONSTRAINT chk_users_is_staff CHECK (is_staff IN (0, 1)),
    CONSTRAINT chk_users_is_superuser CHECK (is_superuser IN (0, 1))
);

CREATE SEQUENCE users_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_is_active ON users(is_active);
CREATE INDEX idx_users_employee_id ON users(employee_id);

-- ============================================
-- TEAMS TABLE
-- ============================================
CREATE TABLE teams (
    id NUMBER(19) NOT NULL,
    name VARCHAR2(200) NOT NULL,
    description CLOB,
    team_lead_id NUMBER(19),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    is_active NUMBER(1) DEFAULT 1 NOT NULL,
    CONSTRAINT pk_teams PRIMARY KEY (id),
    CONSTRAINT uk_teams_name UNIQUE (name),
    CONSTRAINT fk_teams_team_lead FOREIGN KEY (team_lead_id) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_teams_is_active CHECK (is_active IN (0, 1))
);

CREATE SEQUENCE teams_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_teams_team_lead ON teams(team_lead_id);
CREATE INDEX idx_teams_is_active ON teams(is_active);

-- ============================================
-- TEAMS_MEMBERS (Many-to-Many relationship)
-- ============================================
CREATE TABLE teams_members (
    id NUMBER(19) NOT NULL,
    team_id NUMBER(19) NOT NULL,
    user_id NUMBER(19) NOT NULL,
    CONSTRAINT pk_teams_members PRIMARY KEY (id),
    CONSTRAINT uk_teams_members UNIQUE (team_id, user_id),
    CONSTRAINT fk_teams_members_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE,
    CONSTRAINT fk_teams_members_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE SEQUENCE teams_members_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_teams_members_team ON teams_members(team_id);
CREATE INDEX idx_teams_members_user ON teams_members(user_id);

-- ============================================
-- PROJECTS TABLE
-- ============================================
CREATE TABLE projects (
    id NUMBER(19) NOT NULL,
    name VARCHAR2(300) NOT NULL,
    description CLOB NOT NULL,
    project_code VARCHAR2(50) NOT NULL,
    status VARCHAR2(20) DEFAULT 'PLANNING' NOT NULL,
    priority VARCHAR2(20) DEFAULT 'MEDIUM' NOT NULL,
    manager_id NUMBER(19),
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    budget NUMBER(15,2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT pk_projects PRIMARY KEY (id),
    CONSTRAINT uk_projects_name UNIQUE (name),
    CONSTRAINT uk_projects_code UNIQUE (project_code),
    CONSTRAINT fk_projects_manager FOREIGN KEY (manager_id) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_projects_status CHECK (status IN ('PLANNING', 'IN_PROGRESS', 'ON_HOLD', 'COMPLETED', 'CANCELLED')),
    CONSTRAINT chk_projects_priority CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL')),
    CONSTRAINT chk_projects_dates CHECK (end_date >= start_date)
);

CREATE SEQUENCE projects_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_projects_manager ON projects(manager_id);
CREATE INDEX idx_projects_status ON projects(status);
CREATE INDEX idx_projects_priority ON projects(priority);
CREATE INDEX idx_projects_dates ON projects(start_date, end_date);

-- ============================================
-- PROJECTS_TEAMS (Many-to-Many relationship)
-- ============================================
CREATE TABLE projects_teams (
    id NUMBER(19) NOT NULL,
    project_id NUMBER(19) NOT NULL,
    team_id NUMBER(19) NOT NULL,
    CONSTRAINT pk_projects_teams PRIMARY KEY (id),
    CONSTRAINT uk_projects_teams UNIQUE (project_id, team_id),
    CONSTRAINT fk_projects_teams_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_projects_teams_team FOREIGN KEY (team_id) REFERENCES teams(id) ON DELETE CASCADE
);

CREATE SEQUENCE projects_teams_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_projects_teams_project ON projects_teams(project_id);
CREATE INDEX idx_projects_teams_team ON projects_teams(team_id);

-- ============================================
-- PROJECT_ASSIGNMENTS TABLE
-- ============================================
CREATE TABLE project_assignments (
    id NUMBER(19) NOT NULL,
    project_id NUMBER(19) NOT NULL,
    employee_id NUMBER(19) NOT NULL,
    role_in_project VARCHAR2(100) NOT NULL,
    assigned_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    hours_allocated NUMBER(6,2) DEFAULT 0 NOT NULL,
    CONSTRAINT pk_project_assignments PRIMARY KEY (id),
    CONSTRAINT uk_project_assignments UNIQUE (project_id, employee_id),
    CONSTRAINT fk_proj_assign_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_proj_assign_employee FOREIGN KEY (employee_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE SEQUENCE project_assignments_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_proj_assign_project ON project_assignments(project_id);
CREATE INDEX idx_proj_assign_employee ON project_assignments(employee_id);

-- ============================================
-- BRD_POINTS TABLE
-- ============================================
CREATE TABLE brd_points (
    id NUMBER(19) NOT NULL,
    project_id NUMBER(19) NOT NULL,
    title VARCHAR2(500) NOT NULL,
    description CLOB NOT NULL,
    requirement_code VARCHAR2(50) NOT NULL,
    status VARCHAR2(20) DEFAULT 'PENDING' NOT NULL,
    priority VARCHAR2(20) DEFAULT 'MEDIUM' NOT NULL,
    estimated_hours NUMBER(6,2) NOT NULL,
    actual_hours NUMBER(6,2) DEFAULT 0 NOT NULL,
    assigned_to_id NUMBER(19),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    CONSTRAINT pk_brd_points PRIMARY KEY (id),
    CONSTRAINT uk_brd_requirement_code UNIQUE (requirement_code),
    CONSTRAINT fk_brd_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_brd_assigned_to FOREIGN KEY (assigned_to_id) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_brd_status CHECK (status IN ('PENDING', 'IN_PROGRESS', 'COMPLETED', 'REJECTED')),
    CONSTRAINT chk_brd_priority CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
);

CREATE SEQUENCE brd_points_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_brd_project ON brd_points(project_id);
CREATE INDEX idx_brd_assigned_to ON brd_points(assigned_to_id);
CREATE INDEX idx_brd_status ON brd_points(status);
CREATE INDEX idx_brd_requirement_code ON brd_points(requirement_code);

-- ============================================
-- TASKS TABLE
-- ============================================
CREATE TABLE tasks (
    id NUMBER(19) NOT NULL,
    brd_point_id NUMBER(19) NOT NULL,
    project_id NUMBER(19) NOT NULL,
    title VARCHAR2(500) NOT NULL,
    description CLOB,
    status VARCHAR2(20) DEFAULT 'TODO' NOT NULL,
    assigned_to_id NUMBER(19),
    estimated_hours NUMBER(6,2) NOT NULL,
    actual_hours NUMBER(6,2) DEFAULT 0 NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    due_date DATE,
    CONSTRAINT pk_tasks PRIMARY KEY (id),
    CONSTRAINT fk_tasks_brd_point FOREIGN KEY (brd_point_id) REFERENCES brd_points(id) ON DELETE CASCADE,
    CONSTRAINT fk_tasks_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT fk_tasks_assigned_to FOREIGN KEY (assigned_to_id) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_tasks_status CHECK (status IN ('TODO', 'IN_PROGRESS', 'REVIEW', 'COMPLETED', 'BLOCKED'))
);

CREATE SEQUENCE tasks_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_tasks_brd_point ON tasks(brd_point_id);
CREATE INDEX idx_tasks_project ON tasks(project_id);
CREATE INDEX idx_tasks_assigned_to ON tasks(assigned_to_id);
CREATE INDEX idx_tasks_status ON tasks(status);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);

-- ============================================
-- EMPLOYEE_PERFORMANCE TABLE
-- ============================================
CREATE TABLE employee_performance (
    id NUMBER(19) NOT NULL,
    employee_id NUMBER(19) NOT NULL,
    project_id NUMBER(19) NOT NULL,
    tasks_completed NUMBER(10) DEFAULT 0 NOT NULL,
    tasks_in_progress NUMBER(10) DEFAULT 0 NOT NULL,
    total_hours_logged NUMBER(10,2) DEFAULT 0 NOT NULL,
    quality_rating NUMBER(3,2) DEFAULT 0 NOT NULL,
    lines_of_code NUMBER(10) DEFAULT 0,
    bugs_fixed NUMBER(10) DEFAULT 0 NOT NULL,
    features_delivered NUMBER(10) DEFAULT 0 NOT NULL,
    period_start DATE NOT NULL,
    period_end DATE NOT NULL,
    notes CLOB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT pk_employee_performance PRIMARY KEY (id),
    CONSTRAINT uk_emp_perf UNIQUE (employee_id, project_id, period_start, period_end),
    CONSTRAINT fk_emp_perf_employee FOREIGN KEY (employee_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_emp_perf_project FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    CONSTRAINT chk_emp_perf_quality CHECK (quality_rating >= 0 AND quality_rating <= 5),
    CONSTRAINT chk_emp_perf_dates CHECK (period_end >= period_start)
);

CREATE SEQUENCE employee_performance_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_emp_perf_employee ON employee_performance(employee_id);
CREATE INDEX idx_emp_perf_project ON employee_performance(project_id);
CREATE INDEX idx_emp_perf_period ON employee_performance(period_start, period_end);

-- ============================================
-- ACTIVITY_LOGS TABLE
-- ============================================
CREATE TABLE activity_logs (
    id NUMBER(19) NOT NULL,
    user_id NUMBER(19),
    action VARCHAR2(20) NOT NULL,
    entity_type VARCHAR2(50) NOT NULL,
    entity_id NUMBER(10) NOT NULL,
    description CLOB NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    ip_address VARCHAR2(45),
    CONSTRAINT pk_activity_logs PRIMARY KEY (id),
    CONSTRAINT fk_activity_logs_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
    CONSTRAINT chk_activity_action CHECK (action IN ('CREATE', 'UPDATE', 'DELETE', 'ASSIGN', 'COMPLETE'))
);

CREATE SEQUENCE activity_logs_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_activity_logs_user ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_timestamp ON activity_logs(timestamp);
CREATE INDEX idx_activity_logs_entity ON activity_logs(entity_type, entity_id);

-- ============================================
-- COMMENTS TABLE
-- ============================================
CREATE TABLE comments (
    id NUMBER(19) NOT NULL,
    entity_type VARCHAR2(20) NOT NULL,
    entity_id NUMBER(10) NOT NULL,
    author_id NUMBER(19) NOT NULL,
    content CLOB NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT pk_comments PRIMARY KEY (id),
    CONSTRAINT fk_comments_author FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT chk_comments_entity CHECK (entity_type IN ('PROJECT', 'BRD', 'TASK'))
);

CREATE SEQUENCE comments_seq START WITH 1 INCREMENT BY 1;

CREATE INDEX idx_comments_entity ON comments(entity_type, entity_id);
CREATE INDEX idx_comments_author ON comments(author_id);
CREATE INDEX idx_comments_created ON comments(created_at);

-- ============================================
-- TRIGGERS FOR AUTO-INCREMENT
-- ============================================

-- Users trigger
CREATE OR REPLACE TRIGGER users_bir 
BEFORE INSERT ON users 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT users_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Teams trigger
CREATE OR REPLACE TRIGGER teams_bir 
BEFORE INSERT ON teams 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT teams_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Teams members trigger
CREATE OR REPLACE TRIGGER teams_members_bir 
BEFORE INSERT ON teams_members 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT teams_members_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Projects trigger
CREATE OR REPLACE TRIGGER projects_bir 
BEFORE INSERT ON projects 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT projects_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Projects teams trigger
CREATE OR REPLACE TRIGGER projects_teams_bir 
BEFORE INSERT ON projects_teams 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT projects_teams_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Project assignments trigger
CREATE OR REPLACE TRIGGER project_assignments_bir 
BEFORE INSERT ON project_assignments 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT project_assignments_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- BRD points trigger
CREATE OR REPLACE TRIGGER brd_points_bir 
BEFORE INSERT ON brd_points 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT brd_points_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Tasks trigger
CREATE OR REPLACE TRIGGER tasks_bir 
BEFORE INSERT ON tasks 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT tasks_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Employee performance trigger
CREATE OR REPLACE TRIGGER employee_performance_bir 
BEFORE INSERT ON employee_performance 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT employee_performance_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Activity logs trigger
CREATE OR REPLACE TRIGGER activity_logs_bir 
BEFORE INSERT ON activity_logs 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT activity_logs_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- Comments trigger
CREATE OR REPLACE TRIGGER comments_bir 
BEFORE INSERT ON comments 
FOR EACH ROW
BEGIN
  IF :NEW.id IS NULL THEN
    SELECT comments_seq.NEXTVAL INTO :NEW.id FROM dual;
  END IF;
END;
/

-- ============================================
-- SAMPLE DATA (Optional - for testing)
-- ============================================

-- Insert sample admin user (password: admin123)
-- Note: In production, use Django's createsuperuser command
INSERT INTO users (id, email, password, first_name, last_name, role, employee_id, is_active, is_staff, is_superuser)
VALUES (users_seq.NEXTVAL, 'admin@orom.com', 'pbkdf2_sha256$260000$samplehash', 'System', 'Administrator', 'ADMIN', 'EMP001', 1, 1, 1);

COMMIT;

-- ============================================
-- VERIFICATION
-- ============================================
SET PAGESIZE 100;
SELECT table_name FROM user_tables ORDER BY table_name;

DBMS_OUTPUT.PUT_LINE('Schema creation completed successfully!');
DBMS_OUTPUT.PUT_LINE('Total tables created: 11');
DBMS_OUTPUT.PUT_LINE('Total sequences created: 11');
DBMS_OUTPUT.PUT_LINE('Total triggers created: 11');
