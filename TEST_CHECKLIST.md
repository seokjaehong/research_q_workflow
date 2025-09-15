# 테스트 체크리스트

## 1. 단위 테스트 (Unit Tests)

### 모델 테스트
- [ ] `Workflow` 모델 생성/수정/삭제
- [ ] `QuestionNode` 모델 CRUD 작업
- [ ] `Option` 모델 연관 관계
- [ ] `WorkflowExport` 모델 파일 관리
- [ ] 모델 필드 검증 (최대 길이, 필수 필드 등)
- [ ] 모델 메서드 기능 (`get_nodes`, `get_edges`, `validate_workflow`)

### 검증 로직 테스트
- [ ] 올바른 워크플로우 구조 검증
- [ ] 중복 노드 ID 감지
- [ ] 빈 필드 검증
- [ ] 잘못된 참조 감지
- [ ] 순환 참조 감지
- [ ] 고아 노드 감지
- [ ] MCQ 노드 옵션 검증
- [ ] 워크플로우 한계 제한 검증

### 직렬화 테스트
- [ ] `WorkflowSerializer` 데이터 변환
- [ ] `QuestionNodeSerializer` 중첩 관계
- [ ] `OptionSerializer` 옵션 데이터
- [ ] 잘못된 데이터 입력 처리
- [ ] 필수 필드 누락 처리

## 2. 통합 테스트 (Integration Tests)

### API 엔드포인트 테스트
- [ ] `GET /api/workflows/` - 워크플로우 목록
- [ ] `POST /api/workflows/` - 워크플로우 생성
- [ ] `GET /api/workflows/{id}/` - 워크플로우 조회
- [ ] `PUT /api/workflows/{id}/` - 워크플로우 수정
- [ ] `DELETE /api/workflows/{id}/` - 워크플로우 삭제
- [ ] `POST /api/workflows/{id}/export_docx/` - DOCX 내보내기
- [ ] `POST /api/workflows/{id}/validate_workflow/` - 워크플로우 검증
- [ ] `POST /api/workflows/{id}/duplicate/` - 워크플로우 복사

### 인증 및 권한 테스트
- [ ] 인증되지 않은 사용자 접근 차단
- [ ] 사용자별 데이터 격리 (다른 사용자 워크플로우 접근 불가)
- [ ] JWT 토큰 검증
- [ ] 권한 기반 접근 제어

### 데이터베이스 연동 테스트
- [ ] 트랜잭션 롤백 처리
- [ ] 데이터베이스 제약 조건 검증
- [ ] 외래키 무결성 검사
- [ ] 대용량 데이터 처리 성능

## 3. 기능 테스트 (Functional Tests)

### 워크플로우 편집기 테스트
- [ ] 새 노드 추가
- [ ] 노드 편집 (제목, 질문 텍스트, 유형 변경)
- [ ] 노드 삭제 및 관련 연결 정리
- [ ] 옵션 추가/편집/삭제
- [ ] 노드 간 연결 생성/삭제
- [ ] 드래그 앤 드롭 기능
- [ ] 실시간 저장 기능

### ReactFlow 통합 테스트
- [ ] 노드 렌더링
- [ ] 엣지 연결
- [ ] 노드 위치 저장/복원
- [ ] 미니맵 기능
- [ ] 줌/패닝 기능
- [ ] 캔버스 배경 설정

### DOCX 내보내기 테스트
- [ ] 기본 워크플로우 내보내기
- [ ] 복잡한 분기 구조 내보내기
- [ ] 한글 텍스트 지원
- [ ] 이미지/차트 포함 (해당시)
- [ ] 파일 다운로드 기능
- [ ] 생성된 파일 유효성 검증

## 4. 사용자 인터페이스 테스트

### 브라우저 호환성
- [ ] Chrome 최신 버전
- [ ] Firefox 최신 버전
- [ ] Safari (macOS)
- [ ] Edge (Windows)

### 반응형 디자인
- [ ] 데스크톱 (1920x1080)
- [ ] 노트북 (1366x768)
- [ ] 태블릿 (768x1024)
- [ ] 모바일 (375x667)

### 사용자 경험
- [ ] 로딩 상태 표시
- [ ] 오류 메시지 표시
- [ ] 성공 알림
- [ ] 도움말/툴팁
- [ ] 키보드 단축키

## 5. 성능 테스트

### 응답 시간 테스트
- [ ] API 응답 시간 < 1초 (일반 요청)
- [ ] 워크플로우 로딩 < 2초 (100개 노드)
- [ ] DOCX 생성 < 5초 (100개 노드)
- [ ] 대용량 데이터 처리 성능

### 동시 사용자 테스트
- [ ] 10명 동시 접속
- [ ] 50명 동시 편집
- [ ] 동시 내보내기 처리

### 메모리 사용량
- [ ] 브라우저 메모리 누수 검사
- [ ] 서버 메모리 사용량 모니터링
- [ ] 대용량 워크플로우 메모리 효율성

## 6. 보안 테스트

### 입력 검증
- [ ] SQL 인젝션 방지
- [ ] XSS 공격 방지
- [ ] CSRF 토큰 검증
- [ ] 파일 업로드 보안 (해당시)

### 인증 보안
- [ ] JWT 토큰 만료 처리
- [ ] 비밀번호 암호화
- [ ] 세션 관리
- [ ] 브루트 포스 공격 방지

### 데이터 보호
- [ ] 개인정보 암호화
- [ ] 데이터베이스 암호화
- [ ] 안전한 파일 저장
- [ ] 로그 보안

## 7. 에러 처리 테스트

### 클라이언트 오류 처리
- [ ] 네트워크 연결 실패
- [ ] API 응답 오류
- [ ] 잘못된 사용자 입력
- [ ] 브라우저 호환성 문제

### 서버 오류 처리
- [ ] 데이터베이스 연결 실패
- [ ] 파일 시스템 오류
- [ ] 메모리 부족
- [ ] 외부 서비스 장애

## 8. 배포 및 운영 테스트

### 배포 테스트
- [ ] Docker 컨테이너 빌드
- [ ] 정적 파일 서빙
- [ ] 데이터베이스 마이그레이션
- [ ] 환경 변수 설정

### 백업 및 복구
- [ ] 데이터베이스 백업
- [ ] 파일 시스템 백업
- [ ] 백업 복구 테스트
- [ ] 재해 복구 절차

### 모니터링
- [ ] 로그 수집
- [ ] 성능 메트릭 수집
- [ ] 알림 설정
- [ ] 헬스체크 엔드포인트

## 9. 접근성 테스트

### 웹 접근성
- [ ] 키보드 네비게이션
- [ ] 스크린 리더 지원
- [ ] 색상 대비
- [ ] 대체 텍스트

### 국제화
- [ ] 다국어 지원 (한글/영어)
- [ ] 날짜/시간 형식
- [ ] 숫자 형식
- [ ] RTL 언어 지원 (해당시)

## 테스트 실행 명령어

### Django 백엔드 테스트
```bash
# 모든 테스트 실행
python manage.py test

# 특정 앱 테스트
python manage.py test survey

# 커버리지 포함 테스트
coverage run --source='.' manage.py test
coverage report
coverage html

# 특정 테스트 클래스 실행
python manage.py test survey.tests.WorkflowModelTest

# 특정 테스트 메서드 실행
python manage.py test survey.tests.WorkflowModelTest.test_create_workflow
```

### React 프론트엔드 테스트
```bash
# 모든 테스트 실행
npm test

# 커버리지 포함 테스트
npm test -- --coverage

# 특정 테스트 파일 실행
npm test FlowEditor.test.js

# E2E 테스트 (Cypress)
npm run test:e2e
```

### API 테스트 (선택사항)
```bash
# Postman 컬렉션 실행
newman run survey_api_tests.postman_collection.json

# 부하 테스트 (artillery)
artillery run load-test.yml
```

## 테스트 데이터 관리

### Fixtures
- [ ] 기본 사용자 데이터
- [ ] 샘플 워크플로우 데이터
- [ ] 테스트 시나리오별 데이터

### 팩토리 패턴
```python
# 예시: factory_boy 사용
class WorkflowFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Workflow
    
    title = factory.Faker('sentence', nb_words=3)
    owner = factory.SubFactory(UserFactory)
    workflow_data = factory.LazyFunction(lambda: TEST_WORKFLOWS['simple_linear'])
```

## 테스트 자동화

### CI/CD 파이프라인
- [ ] GitHub Actions 설정
- [ ] 자동 테스트 실행
- [ ] 코드 품질 검사 (lint, type check)
- [ ] 보안 스캔
- [ ] 배포 전 테스트 검증

### 테스트 보고서
- [ ] 테스트 커버리지 리포트
- [ ] 성능 테스트 결과
- [ ] 보안 스캔 결과
- [ ] 접근성 검사 결과