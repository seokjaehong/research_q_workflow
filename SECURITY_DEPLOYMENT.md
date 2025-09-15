# 보안 및 배포 가이드

## 1. 보안 설정

### Django 보안 설정

#### settings.py 보안 구성
```python
# backend/settings.py

# 프로덕션 환경에서 반드시 설정
DEBUG = False
ALLOWED_HOSTS = ['your-domain.com', '10.0.0.1']  # 실제 도메인으로 변경

# 보안 키 설정 (환경변수 사용)
SECRET_KEY = os.environ.get('DJANGO_SECRET_KEY')
if not SECRET_KEY:
    raise ValueError("DJANGO_SECRET_KEY environment variable is required")

# 데이터베이스 보안
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': os.environ.get('DB_NAME'),
        'USER': os.environ.get('DB_USER'),
        'PASSWORD': os.environ.get('DB_PASSWORD'),
        'HOST': os.environ.get('DB_HOST'),
        'PORT': os.environ.get('DB_PORT', '3306'),
        'OPTIONS': {
            'sql_mode': 'STRICT_TRANS_TABLES',
            'charset': 'utf8mb4',
            'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        }
    }
}

# HTTPS 강제
SECURE_SSL_REDIRECT = True
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SECURE_HSTS_SECONDS = 31536000  # 1년
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# 쿠키 보안
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_HTTPONLY = True
CSRF_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Strict'
CSRF_COOKIE_SAMESITE = 'Strict'

# 보안 헤더
SECURE_CONTENT_TYPE_NOSNIFF = True
SECURE_BROWSER_XSS_FILTER = True
X_FRAME_OPTIONS = 'DENY'

# CORS 설정 (React 앱용)
CORS_ALLOWED_ORIGINS = [
    "https://your-frontend-domain.com",
]
CORS_ALLOW_CREDENTIALS = True

# JWT 보안 설정
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'VERIFYING_KEY': None,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

# 파일 업로드 보안
FILE_UPLOAD_MAX_MEMORY_SIZE = 5242880  # 5MB
DATA_UPLOAD_MAX_MEMORY_SIZE = FILE_UPLOAD_MAX_MEMORY_SIZE
FILE_UPLOAD_PERMISSIONS = 0o644
SECURE_FILE_UPLOAD_PATH = os.environ.get('SECURE_FILE_PATH', '/var/app/secure_uploads/')

# 로깅 보안
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {process:d} {thread:d} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/survey_map/django.log',
            'maxBytes': 1024*1024*15,  # 15MB
            'backupCount': 10,
            'formatter': 'verbose',
        },
        'security': {
            'level': 'WARNING',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': '/var/log/survey_map/security.log',
            'maxBytes': 1024*1024*15,
            'backupCount': 10,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
        'django.security': {
            'handlers': ['security'],
            'level': 'WARNING',
            'propagate': False,
        },
        'survey': {
            'handlers': ['file'],
            'level': 'INFO',
            'propagate': True,
        },
    },
}

# Rate Limiting (django-ratelimit)
RATELIMIT_ENABLE = True
RATELIMIT_USE_CACHE = 'default'
RATELIMIT_VIEW = 'survey.views.ratelimited'
```

### 입력 검증 및 보안

#### Custom 검증 데코레이터
```python
# backend/survey/security.py
from functools import wraps
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from ratelimit.decorators import ratelimit
import bleach
import re

def sanitize_html(text):
    """HTML 태그 제거 및 XSS 방지"""
    if not text:
        return text
    
    allowed_tags = []  # HTML 태그 허용 안함
    allowed_attributes = {}
    
    return bleach.clean(text, tags=allowed_tags, attributes=allowed_attributes, strip=True)

def validate_node_id(node_id):
    """노드 ID 형식 검증"""
    if not re.match(r'^[a-zA-Z0-9_-]+$', node_id):
        raise ValueError("Invalid node ID format")
    if len(node_id) > 50:
        raise ValueError("Node ID too long")
    return True

def secure_workflow_access(view_func):
    """워크플로우 접근 권한 검증"""
    @wraps(view_func)
    def wrapper(request, *args, **kwargs):
        workflow_id = kwargs.get('pk')
        if workflow_id:
            try:
                workflow = Workflow.objects.get(pk=workflow_id, owner=request.user)
                request.workflow = workflow
            except Workflow.DoesNotExist:
                raise PermissionDenied("Access denied")
        return view_func(request, *args, **kwargs)
    return wrapper

@method_decorator([
    login_required,
    csrf_protect,
    never_cache,
    ratelimit(key='user', rate='100/h', method='POST'),
], name='dispatch')
class SecureWorkflowViewSet(viewsets.ModelViewSet):
    """보안이 강화된 워크플로우 ViewSet"""
    # ViewSet 구현...
```

### 파일 보안

#### 파일 생성 보안
```python
# backend/survey/file_security.py
import os
import tempfile
import uuid
from pathlib import Path
from django.conf import settings
from django.core.exceptions import SuspiciousFileOperation

class SecureFileHandler:
    """안전한 파일 처리 클래스"""
    
    def __init__(self):
        self.allowed_extensions = ['.docx', '.pdf']
        self.max_file_size = 50 * 1024 * 1024  # 50MB
        self.secure_path = settings.SECURE_FILE_UPLOAD_PATH
        
    def create_secure_filename(self, original_name=None):
        """안전한 파일명 생성"""
        unique_id = str(uuid.uuid4())
        timestamp = str(int(time.time()))
        
        if original_name:
            # 위험한 문자 제거
            safe_name = re.sub(r'[^\w\-_\.]', '', original_name)
            extension = Path(safe_name).suffix.lower()
            
            if extension not in self.allowed_extensions:
                extension = '.docx'  # 기본 확장자
            
            return f"{timestamp}_{unique_id}{extension}"
        else:
            return f"{timestamp}_{unique_id}.docx"
    
    def validate_file_path(self, file_path):
        """파일 경로 검증"""
        abs_path = os.path.abspath(file_path)
        secure_dir = os.path.abspath(self.secure_path)
        
        # 디렉토리 탐색 공격 방지
        if not abs_path.startswith(secure_dir):
            raise SuspiciousFileOperation("File path outside secure directory")
        
        return abs_path
    
    def create_secure_file(self, content, filename=None):
        """보안 디렉토리에 파일 생성"""
        os.makedirs(self.secure_path, exist_ok=True)
        
        secure_filename = self.create_secure_filename(filename)
        file_path = os.path.join(self.secure_path, secure_filename)
        
        # 중복 파일명 처리
        counter = 1
        base_path = file_path
        while os.path.exists(file_path):
            name, ext = os.path.splitext(base_path)
            file_path = f"{name}_{counter}{ext}"
            counter += 1
        
        # 파일 생성 (안전한 권한으로)
        with open(file_path, 'wb') as f:
            f.write(content)
        
        # 파일 권한 설정
        os.chmod(file_path, 0o644)
        
        return file_path
```

## 2. 배포 설정

### Docker 설정

#### Dockerfile (백엔드)
```dockerfile
# backend/Dockerfile
FROM python:3.11-slim

# 보안 업데이트
RUN apt-get update && apt-get upgrade -y \
    && apt-get install -y --no-install-recommends \
        build-essential \
        libmysqlclient-dev \
        pkg-config \
    && rm -rf /var/lib/apt/lists/*

# 비root 사용자 생성
RUN groupadd -r django && useradd -r -g django django

# 작업 디렉토리 설정
WORKDIR /app

# 의존성 설치
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 앱 코드 복사
COPY . .

# 정적 파일 디렉토리 생성
RUN mkdir -p /app/staticfiles /app/media /var/log/survey_map

# 소유권 변경
RUN chown -R django:django /app /var/log/survey_map

# 비root 사용자로 실행
USER django

# 포트 노출
EXPOSE 8000

# 헬스체크
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/health/ || exit 1

# 시작 명령
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "4", "project.wsgi:application"]
```

#### Dockerfile (프론트엔드)
```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

FROM nginx:alpine

# 보안 설정
RUN rm -rf /usr/share/nginx/html/*
COPY --from=builder /app/build /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

# 비root 사용자로 실행
RUN addgroup -g 1001 -S nginx \
    && adduser -S -D -H -u 1001 -h /var/cache/nginx -s /sbin/nologin -G nginx -g nginx nginx

USER nginx

EXPOSE 3000

CMD ["nginx", "-g", "daemon off;"]
```

#### docker-compose.yml (프로덕션)
```yaml
version: '3.8'

services:
  db:
    image: mysql:8.0
    restart: unless-stopped
    environment:
      MYSQL_ROOT_PASSWORD: ${DB_ROOT_PASSWORD}
      MYSQL_DATABASE: ${DB_NAME}
      MYSQL_USER: ${DB_USER}
      MYSQL_PASSWORD: ${DB_PASSWORD}
    volumes:
      - db_data:/var/lib/mysql
      - ./mysql-init:/docker-entrypoint-initdb.d
    networks:
      - backend
    command: >
      --default-authentication-plugin=mysql_native_password
      --sql-mode=STRICT_TRANS_TABLES,NO_ZERO_DATE,NO_ZERO_IN_DATE,ERROR_FOR_DIVISION_BY_ZERO
      --max-connections=1000
      --innodb-buffer-pool-size=1G

  redis:
    image: redis:7-alpine
    restart: unless-stopped
    command: redis-server --requirepass ${REDIS_PASSWORD}
    networks:
      - backend
    volumes:
      - redis_data:/data

  backend:
    build: ./backend
    restart: unless-stopped
    environment:
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - DB_HOST=db
      - DB_NAME=${DB_NAME}
      - DB_USER=${DB_USER}
      - DB_PASSWORD=${DB_PASSWORD}
      - REDIS_URL=redis://:${REDIS_PASSWORD}@redis:6379/0
      - DEBUG=False
      - ALLOWED_HOSTS=${ALLOWED_HOSTS}
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
      - logs_volume:/var/log/survey_map
    depends_on:
      - db
      - redis
    networks:
      - backend
      - frontend

  frontend:
    build: ./frontend
    restart: unless-stopped
    environment:
      - REACT_APP_API_URL=${REACT_APP_API_URL}
    networks:
      - frontend

  nginx:
    image: nginx:alpine
    restart: unless-stopped
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf
      - ./nginx/ssl:/etc/nginx/ssl
      - static_volume:/var/www/static
      - media_volume:/var/www/media
      - logs_volume:/var/log/nginx
    depends_on:
      - backend
      - frontend
    networks:
      - frontend

  certbot:
    image: certbot/certbot
    volumes:
      - ./nginx/ssl:/etc/letsencrypt
      - ./nginx/certbot-webroot:/var/www/certbot
    command: certonly --webroot --webroot-path=/var/www/certbot --email ${SSL_EMAIL} --agree-tos --no-eff-email -d ${DOMAIN}

networks:
  frontend:
  backend:

volumes:
  db_data:
  redis_data:
  static_volume:
  media_volume:
  logs_volume:
```

### Nginx 설정

#### nginx.conf
```nginx
# nginx/nginx.conf
user nginx;
worker_processes auto;
error_log /var/log/nginx/error.log warn;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;
    
    # 보안 헤더
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "no-referrer-when-downgrade" always;
    add_header Content-Security-Policy "default-src 'self' http: https: data: blob: 'unsafe-inline'" always;
    
    # Gzip 압축
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;
    
    # Rate Limiting
    limit_req_zone $binary_remote_addr zone=api:10m rate=10r/s;
    limit_req_zone $binary_remote_addr zone=login:10m rate=1r/s;
    
    # SSL 설정
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_prefer_server_ciphers off;
    ssl_session_cache shared:SSL:10m;
    ssl_session_timeout 10m;
    
    # HTTP -> HTTPS 리다이렉트
    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }
    
    # HTTPS 서버
    server {
        listen 443 ssl http2;
        server_name your-domain.com;
        
        ssl_certificate /etc/nginx/ssl/live/your-domain.com/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/live/your-domain.com/privkey.pem;
        
        # 프론트엔드 (React)
        location / {
            proxy_pass http://frontend:3000;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_cache_bypass $http_upgrade;
        }
        
        # 백엔드 API
        location /api/ {
            limit_req zone=api burst=20 nodelay;
            
            proxy_pass http://backend:8000;
            proxy_http_version 1.1;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # 파일 업로드 크기 제한
            client_max_body_size 50M;
        }
        
        # 로그인 API (더 엄격한 제한)
        location /api/auth/login/ {
            limit_req zone=login burst=5 nodelay;
            proxy_pass http://backend:8000;
            # ... 기타 proxy 설정
        }
        
        # 정적 파일
        location /static/ {
            alias /var/www/static/;
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
        
        # 미디어 파일
        location /media/ {
            alias /var/www/media/;
            expires 1M;
            add_header Cache-Control "public";
        }
        
        # 보안
        location ~ /\.ht {
            deny all;
        }
        
        location = /robots.txt {
            return 200 "User-agent: *\nDisallow: /admin/\nDisallow: /api/\n";
            add_header Content-Type text/plain;
        }
    }
}
```

### 환경 변수 설정

#### .env (프로덕션)
```bash
# .env.production
# Django 설정
DJANGO_SECRET_KEY=your-very-long-and-random-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com

# 데이터베이스
DB_HOST=db
DB_NAME=survey_map_prod
DB_USER=survey_user
DB_PASSWORD=very-secure-password
DB_ROOT_PASSWORD=root-secure-password

# Redis
REDIS_PASSWORD=redis-secure-password

# SSL
DOMAIN=your-domain.com
SSL_EMAIL=admin@your-domain.com

# React
REACT_APP_API_URL=https://your-domain.com

# 파일 업로드
SECURE_FILE_PATH=/var/app/secure_uploads

# 이메일 (선택사항)
EMAIL_HOST=smtp.your-provider.com
EMAIL_PORT=587
EMAIL_HOST_USER=noreply@your-domain.com
EMAIL_HOST_PASSWORD=email-password
EMAIL_USE_TLS=True
```

## 3. 모니터링 및 로깅

### 로그 수집 및 분석

#### Logrotate 설정
```bash
# /etc/logrotate.d/survey_map
/var/log/survey_map/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 django django
    postrotate
        systemctl reload survey_map
    endscript
}
```

### 헬스체크 엔드포인트

#### Django 헬스체크
```python
# backend/survey/views.py
from django.http import JsonResponse
from django.db import connection
from django.core.cache import cache
import redis
import time

def health_check(request):
    """시스템 헬스체크"""
    health_data = {
        'status': 'healthy',
        'timestamp': time.time(),
        'checks': {}
    }
    
    # 데이터베이스 체크
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
        health_data['checks']['database'] = 'healthy'
    except Exception as e:
        health_data['checks']['database'] = f'error: {str(e)}'
        health_data['status'] = 'unhealthy'
    
    # Redis 체크
    try:
        cache.set('health_check', 'ok', 30)
        cache.get('health_check')
        health_data['checks']['cache'] = 'healthy'
    except Exception as e:
        health_data['checks']['cache'] = f'error: {str(e)}'
        health_data['status'] = 'unhealthy'
    
    # 디스크 공간 체크
    try:
        import shutil
        total, used, free = shutil.disk_usage('/')
        free_percent = (free / total) * 100
        
        if free_percent < 10:
            health_data['checks']['disk'] = f'warning: {free_percent:.1f}% free'
        else:
            health_data['checks']['disk'] = 'healthy'
    except Exception as e:
        health_data['checks']['disk'] = f'error: {str(e)}'
    
    status_code = 200 if health_data['status'] == 'healthy' else 503
    return JsonResponse(health_data, status=status_code)
```

## 4. 백업 및 복구

### 데이터베이스 백업

#### 백업 스크립트
```bash
#!/bin/bash
# backup_db.sh

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="/var/backups/survey_map"
DB_NAME="survey_map_prod"
DB_USER="survey_user"
DB_PASSWORD="db-password"
RETENTION_DAYS=30

# 백업 디렉토리 생성
mkdir -p $BACKUP_DIR

# MySQL 백업
mysqldump -u $DB_USER -p$DB_PASSWORD \
  --single-transaction \
  --routines \
  --triggers \
  $DB_NAME | gzip > $BACKUP_DIR/db_backup_$DATE.sql.gz

# 오래된 백업 정리
find $BACKUP_DIR -name "db_backup_*.sql.gz" -mtime +$RETENTION_DAYS -delete

# S3 업로드 (선택사항)
aws s3 cp $BACKUP_DIR/db_backup_$DATE.sql.gz \
  s3://your-backup-bucket/survey_map/database/

echo "Database backup completed: $DATE"
```

#### 복구 스크립트
```bash
#!/bin/bash
# restore_db.sh

if [ $# -eq 0 ]; then
    echo "Usage: $0 <backup_file.sql.gz>"
    exit 1
fi

BACKUP_FILE=$1
DB_NAME="survey_map_prod"
DB_USER="survey_user"
DB_PASSWORD="db-password"

echo "Restoring database from $BACKUP_FILE"
echo "WARNING: This will overwrite the current database!"
read -p "Are you sure? (y/N): " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    # 백업 파일 압축 해제 및 복구
    gunzip -c $BACKUP_FILE | mysql -u $DB_USER -p$DB_PASSWORD $DB_NAME
    echo "Database restore completed"
else
    echo "Restore cancelled"
fi
```

### 정기 백업 설정

#### Cron 작업
```bash
# crontab -e
# 매일 새벽 2시에 백업 실행
0 2 * * * /usr/local/bin/backup_db.sh

# 매주 일요일 새벽 3시에 전체 시스템 백업
0 3 * * 0 /usr/local/bin/full_backup.sh
```

## 5. 성능 최적화

### 데이터베이스 최적화

#### MySQL 설정 튜닝
```sql
-- my.cnf 설정
[mysqld]
innodb_buffer_pool_size = 1G
innodb_log_file_size = 256M
innodb_flush_log_at_trx_commit = 2
query_cache_type = 1
query_cache_size = 64M
max_connections = 1000
thread_cache_size = 50
table_open_cache = 2000
```

### Redis 캐싱

#### Django 캐시 설정
```python
# settings.py
CACHES = {
    "default": {
        "BACKEND": "django_redis.cache.RedisCache",
        "LOCATION": os.environ.get('REDIS_URL'),
        "OPTIONS": {
            "CLIENT_CLASS": "django_redis.client.DefaultClient",
        }
    }
}

SESSION_ENGINE = "django.contrib.sessions.backends.cache"
SESSION_CACHE_ALIAS = "default"
```

## 6. 배포 자동화

### CI/CD 파이프라인

#### GitHub Actions
```yaml
# .github/workflows/deploy.yml
name: Deploy to Production

on:
  push:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v3
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        pip install -r backend/requirements.txt
    - name: Run tests
      run: |
        cd backend && python manage.py test

  deploy:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
    - uses: actions/checkout@v3
    - name: Deploy to server
      uses: appleboy/ssh-action@v0.1.5
      with:
        host: ${{ secrets.HOST }}
        username: ${{ secrets.USERNAME }}
        key: ${{ secrets.SSH_KEY }}
        script: |
          cd /var/www/survey_map
          git pull origin main
          docker-compose down
          docker-compose build
          docker-compose up -d
          docker-compose exec backend python manage.py migrate
          docker-compose exec backend python manage.py collectstatic --noinput
```

이 가이드는 Survey Map 애플리케이션의 보안 배포를 위한 포괄적인 설정을 제공합니다. 실제 배포 시에는 환경에 맞게 설정을 조정하고, 정기적인 보안 업데이트를 수행해야 합니다.