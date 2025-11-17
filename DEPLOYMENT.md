# OROM - Production Deployment Guide

## Overview

This guide covers deploying OROM to a production environment with proper security, performance, and reliability.

---

## Prerequisites

- Windows Server 2016+ or Linux server
- Oracle Database 12c+ (production instance)
- Python 3.10+
- Node.js 18+
- Web server (IIS/Nginx)
- SSL certificate (for HTTPS)

---

## Production Checklist

### Security
- [ ] Change all default passwords
- [ ] Set strong SECRET_KEY and JWT_SECRET_KEY
- [ ] Disable DEBUG mode
- [ ] Configure proper ALLOWED_HOSTS
- [ ] Set up HTTPS with SSL certificate
- [ ] Implement rate limiting
- [ ] Configure proper CORS settings
- [ ] Enable database encryption
- [ ] Set up regular backups
- [ ] Implement logging and monitoring

### Performance
- [ ] Set up database connection pooling
- [ ] Configure caching (Redis/Memcached)
- [ ] Enable static file compression
- [ ] Set up CDN for static assets
- [ ] Optimize database indexes
- [ ] Configure worker processes

### Reliability
- [ ] Set up automated backups
- [ ] Configure monitoring (Prometheus/Grafana)
- [ ] Set up error tracking (Sentry)
- [ ] Configure log rotation
- [ ] Set up health checks
- [ ] Implement failover strategy

---

## Backend Deployment

### 1. Environment Configuration

Create production `.env`:

```env
# Django Settings
SECRET_KEY=<generate-strong-key>
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=OROM_PROD
DB_USER=orom_prod_user
DB_PASSWORD=<strong-password>
DB_HOST=production-db-server
DB_PORT=1521

# JWT
JWT_SECRET_KEY=<generate-strong-jwt-key>

# CORS
CORS_ALLOW_ALL_ORIGINS=False
CORS_ALLOWED_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### 2. Install Production Dependencies

```bash
pip install gunicorn
pip install whitenoise  # For static files
```

Update `requirements.txt`:
```
gunicorn==21.2.0
whitenoise==6.6.0
```

### 3. Configure Static Files

Add to `settings.py`:

```python
# Static files configuration
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',  # Add this
    # ... other middleware
]
```

### 4. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 5. Run with Gunicorn

```bash
gunicorn orom_backend.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --threads 2 \
    --timeout 60 \
    --access-logfile /var/log/orom/access.log \
    --error-logfile /var/log/orom/error.log
```

### 6. Create Windows Service (Windows Server)

Create `orom-backend.xml`:

```xml
<service>
  <id>OROM-Backend</id>
  <name>OROM Backend Service</name>
  <description>OROM Django Backend API</description>
  <executable>d:\OROM\backend\venv\Scripts\python.exe</executable>
  <arguments>d:\OROM\backend\venv\Scripts\gunicorn.exe orom_backend.wsgi:application --bind 0.0.0.0:8000 --workers 4</arguments>
  <workingdirectory>d:\OROM\backend</workingdirectory>
  <logpath>d:\OROM\logs</logpath>
  <log mode="roll-by-size">
    <sizeThreshold>10240</sizeThreshold>
    <keepFiles>8</keepFiles>
  </log>
</service>
```

### 7. Create systemd Service (Linux)

Create `/etc/systemd/system/orom-backend.service`:

```ini
[Unit]
Description=OROM Backend Service
After=network.target

[Service]
Type=notify
User=orom
Group=orom
WorkingDirectory=/opt/orom/backend
Environment="PATH=/opt/orom/backend/venv/bin"
ExecStart=/opt/orom/backend/venv/bin/gunicorn \
    orom_backend.wsgi:application \
    --bind 0.0.0.0:8000 \
    --workers 4 \
    --threads 2
ExecReload=/bin/kill -s HUP $MAINPID
KillMode=mixed
TimeoutStopSec=5
PrivateTmp=true
Restart=always

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable orom-backend
sudo systemctl start orom-backend
sudo systemctl status orom-backend
```

---

## Frontend Deployment

### 1. Build for Production

Update `frontend/.env.production`:

```env
VITE_API_URL=https://api.yourdomain.com/api
```

Build:

```bash
cd frontend
npm run build
```

This creates optimized files in `dist/` folder.

### 2. Deploy with IIS (Windows)

1. Install IIS with URL Rewrite module
2. Copy `dist/` contents to `C:\inetpub\wwwroot\orom`
3. Create `web.config`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<configuration>
  <system.webServer>
    <rewrite>
      <rules>
        <rule name="React Routes" stopProcessing="true">
          <match url=".*" />
          <conditions logicalGrouping="MatchAll">
            <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
            <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
          </conditions>
          <action type="Rewrite" url="/" />
        </rule>
      </rules>
    </rewrite>
    <staticContent>
      <mimeMap fileExtension=".json" mimeType="application/json" />
      <mimeMap fileExtension=".woff" mimeType="application/font-woff" />
      <mimeMap fileExtension=".woff2" mimeType="application/font-woff2" />
    </staticContent>
  </system.webServer>
</configuration>
```

### 3. Deploy with Nginx (Linux)

Install Nginx:
```bash
sudo apt install nginx
```

Create `/etc/nginx/sites-available/orom`:

```nginx
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/ssl/certs/yourdomain.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.key;
    
    # Frontend
    location / {
        root /var/www/orom;
        index index.html;
        try_files $uri $uri/ /index.html;
        
        # Cache static assets
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/orom /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

---

## Database Setup

### 1. Create Production Database

```sql
-- Connect as SYSDBA
sqlplus sys as sysdba

-- Create tablespace
CREATE TABLESPACE orom_prod_data
DATAFILE '/u01/app/oracle/oradata/PROD/orom_prod_data01.dbf' 
SIZE 2G AUTOEXTEND ON NEXT 500M MAXSIZE 10G;

-- Create user
CREATE USER orom_prod_user IDENTIFIED BY <strong-password>
DEFAULT TABLESPACE orom_prod_data
QUOTA UNLIMITED ON orom_prod_data;

-- Grant privileges
GRANT CONNECT, RESOURCE TO orom_prod_user;
GRANT CREATE SESSION, CREATE TABLE, CREATE SEQUENCE, CREATE TRIGGER TO orom_prod_user;

EXIT;
```

### 2. Run Schema

```bash
sqlplus orom_prod_user/<password>@PROD @create_schema.sql
```

### 3. Set Up Backups

**Windows (RMAN)**:
```cmd
rman target /
CONFIGURE RETENTION POLICY TO RECOVERY WINDOW OF 7 DAYS;
CONFIGURE CONTROLFILE AUTOBACKUP ON;
BACKUP DATABASE PLUS ARCHIVELOG;
```

**Linux (cron)**:
```bash
# Add to crontab
0 2 * * * /opt/oracle/scripts/backup_orom.sh
```

---

## SSL/TLS Configuration

### Using Let's Encrypt (Free)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Get certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo certbot renew --dry-run
```

---

## Monitoring & Logging

### 1. Application Logging

Update `settings.py`:

```python
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/orom/django.log',
            'maxBytes': 1024*1024*15,  # 15MB
            'backupCount': 10,
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}
```

### 2. Database Monitoring

Monitor key metrics:
- Connection pool usage
- Query performance
- Tablespace usage
- Session counts

### 3. Application Monitoring

Use tools like:
- **Prometheus + Grafana**: Metrics and dashboards
- **Sentry**: Error tracking
- **ELK Stack**: Log aggregation

---

## Performance Optimization

### 1. Database

```sql
-- Create additional indexes
CREATE INDEX idx_tasks_assigned_status ON tasks(assigned_to_id, status);
CREATE INDEX idx_brd_project_status ON brd_points(project_id, status);

-- Gather statistics
EXEC DBMS_STATS.GATHER_SCHEMA_STATS('OROM_PROD_USER');
```

### 2. Caching

Install Redis:
```bash
pip install django-redis
```

Add to `settings.py`:
```python
CACHES = {
    'default': {
        'BACKEND': 'django_redis.cache.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
        'OPTIONS': {
            'CLIENT_CLASS': 'django_redis.client.DefaultClient',
        }
    }
}
```

---

## Backup Strategy

### Daily Backups
1. Database full backup (RMAN)
2. Static files backup
3. Media files backup
4. Configuration files backup

### Weekly Backups
1. Full system snapshot
2. Off-site backup copy

### Monthly Backups
1. Archive historical data
2. Test restore procedures

---

## Security Hardening

### Django Settings

```python
# Security settings
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True
```

### Rate Limiting

```bash
pip install django-ratelimit
```

### Regular Updates

```bash
# Update dependencies monthly
pip list --outdated
npm outdated
```

---

## Maintenance

### Regular Tasks

**Daily**:
- Check application logs
- Monitor system resources
- Verify backups completed

**Weekly**:
- Review error reports
- Check disk space
- Update security patches

**Monthly**:
- Review performance metrics
- Update dependencies
- Test disaster recovery

---

## Disaster Recovery

### Recovery Procedures

1. **Database Restore**:
```bash
rman target /
RESTORE DATABASE;
RECOVER DATABASE;
ALTER DATABASE OPEN;
```

2. **Application Restore**:
```bash
# Restore from backup
cp -r /backup/orom/* /opt/orom/
systemctl restart orom-backend
systemctl restart nginx
```

### Testing

Test recovery procedures quarterly to ensure they work.

---

## Contact & Support

For production issues:
- Emergency: [Contact Info]
- Support: [Email/Ticket System]
- Documentation: [Wiki/Confluence]

---

## Version History

- v1.0.0 - Initial production release
- [Future versions]
