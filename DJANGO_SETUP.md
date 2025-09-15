# Django 프로젝트 정확한 설정 순서

## 1. 기본 환경 설정

### Python 가상환경 생성 및 활성화
```bash
# survey_map 디렉토리에서
python -m venv venv

# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### Django 및 필요한 패키지 설치
```bash
pip install django djangorestframework
pip install djangorestframework-simplejwt
pip install django-cors-headers
pip install mysqlclient  # MySQL 연결용
pip install python-docx  # DOCX 생성용
pip install django-extensions
pip install pillow  # 이미지 처리용
```

### requirements.txt 생성
```bash
pip freeze > requirements.txt
```

## 2. Django 프로젝트 생성

### 프로젝트 생성
```bash
# survey_map 디렉토리에서
django-admin startproject backend .
# 또는
django-admin startproject backend
cd backend
```

### 앱 생성
```bash
# backend 디렉토리에서 (manage.py가 있는 곳)
python manage.py startapp survey
python manage.py startapp accounts  # 사용자 관리용 (선택사항)
```

## 3. 프로젝트 구조 (생성 후)
```
survey_map/
├── backend/
│   ├── backend/           # 프로젝트 설정 디렉토리
│   │   ├── __init__.py
│   │   ├── settings.py
│   │   ├── urls.py
│   │   ├── wsgi.py
│   │   └── asgi.py
│   ├── survey/            # 메인 앱
│   │   ├── __init__.py
│   │   ├── admin.py
│   │   ├── apps.py
│   │   ├── models.py
│   │   ├── views.py
│   │   ├── tests.py
│   │   ├── urls.py        # 직접 생성
│   │   ├── serializers.py # 직접 생성
│   │   └── migrations/
│   ├── manage.py
│   └── requirements.txt
├── frontend/              # React 프로젝트 (별도 생성)
└── README.md
```

## 4. Django 설정 (settings.py)

### 기본 설정 수정
```python
# backend/backend/settings.py
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# INSTALLED_APPS에 추가
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Third party apps
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'django_extensions',
    
    # Local apps
    'survey',
]

# MIDDLEWARE 설정
MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# REST Framework 설정
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': (
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ),
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20
}

# CORS 설정 (개발용)
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # React 개발 서버
]

# 데이터베이스 설정
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'survey_map',
        'USER': 'your_mysql_user',
        'PASSWORD': 'your_mysql_password',
        'HOST': 'localhost',
        'PORT': '3306',
        'OPTIONS': {
            'sql_mode': 'STRICT_TRANS_TABLES',
            'charset': 'utf8mb4',
        }
    }
}

# 국제화 설정
LANGUAGE_CODE = 'ko-kr'
TIME_ZONE = 'Asia/Seoul'
```

## 5. URL 설정

### 프로젝트 메인 URLs
```python
# backend/backend/urls.py
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('survey.urls')),
]
```

### 앱 URLs 생성
```python
# backend/survey/urls.py (새로 생성)
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'workflows', views.WorkflowViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
```

## 6. 데이터베이스 설정 및 마이그레이션

### MySQL 데이터베이스 생성
```sql
-- MySQL에서 실행
CREATE DATABASE survey_map CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'survey_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON survey_map.* TO 'survey_user'@'localhost';
FLUSH PRIVILEGES;
```

### 초기 마이그레이션
```bash
python manage.py makemigrations
python manage.py migrate
```

### 슈퍼유저 생성
```bash
python manage.py createsuperuser
```

## 7. 모델 생성 후 마이그레이션

### 모델 작성 후
```bash
# 모델 변경사항 감지
python manage.py makemigrations survey

# 마이그레이션 적용
python manage.py migrate

# 마이그레이션 상태 확인
python manage.py showmigrations
```

## 8. 개발 서버 실행

```bash
python manage.py runserver
```

브라우저에서 http://127.0.0.1:8000/admin/ 접속하여 관리자 페이지 확인

## 9. React 프론트엔드 생성

```bash
# survey_map 루트 디렉토리에서
npx create-react-app frontend
cd frontend

# 필요한 패키지 설치
npm install @xyflow/react
npm install axios
npm install react-router-dom
```

## 10. 개발 워크플로우

### 새로운 기능 추가할 때
1. 모델 수정 → `makemigrations` → `migrate`
2. 시리얼라이저 작성 (serializers.py)
3. 뷰 작성 (views.py)
4. URL 패턴 추가 (urls.py)
5. 프론트엔드에서 API 호출
6. 테스트 작성

### 자주 사용하는 명령어
```bash
# 개발 서버 실행
python manage.py runserver

# Django 쉘 (데이터 테스트)
python manage.py shell

# 정적 파일 수집 (프로덕션)
python manage.py collectstatic

# 테스트 실행
python manage.py test

# 데이터베이스 초기화 (주의!)
python manage.py flush
```

## 실제 파일 생성 순서

1. **환경 설정**: 가상환경, Django 설치
2. **프로젝트 생성**: `django-admin startproject`
3. **앱 생성**: `python manage.py startapp`
4. **설정 파일 수정**: settings.py, urls.py
5. **모델 정의**: models.py
6. **마이그레이션**: makemigrations, migrate
7. **관리자 설정**: admin.py
8. **API 구현**: serializers.py, views.py
9. **URL 연결**: urls.py
10. **테스트**: tests.py

이렇게 정확한 Django 개발 순서를 따라야 합니다!