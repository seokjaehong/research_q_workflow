# CLAUDE.md - Survey Map 프로젝트 완벽 가이드

Survey Map은 시각적 설문조사 워크플로우 설계 도구로, 전문 마케팅 리서처들이 복잡한 분기형 설문을 노드 기반으로 설계할 수 있는 웹 애플리케이션입니다.

## 🎯 프로젝트 현재 상태

### ✅ 완료된 기능들
- **시각적 워크플로우 편집기**: ReactFlow 기반 드래그앤드롭 인터페이스
- **노드 시스템**: 질문 노드 생성, 편집, 삭제 및 연결
- **인라인 편집**: 더블클릭으로 질문 제목/내용 즉석 수정
- **CSV 업로드**: 대량 질문 일괄 등록 기능
- **자동 배치**: 새 질문을 기존 질문 아래 자동 스택 배치
- **스마트 제안**: 질문 내용 분석하여 적절한 선택지 자동 제안
- **모던 UI**: Tailwind CSS 스타일의 세련된 인터페이스
- **조건부 분기**: 답변에 따른 다음 질문 흐름 관리

## 🏗 아키텍처 구조

```
survey_map/
├── backend/                 # Django 백엔드
│   ├── settings.py         # Django 설정
│   ├── urls.py            # 메인 URL 라우팅
│   └── survey/            # 설문 앱
│       ├── models.py      # 데이터 모델
│       ├── serializers.py # API 직렬화
│       ├── views.py       # API 뷰셋
│       └── urls.py        # 설문 URL 패턴
├── frontend/              # React 프론트엔드
│   └── src/
│       ├── components/
│       │   ├── FlowEditor.js      # 메인 워크플로우 에디터
│       │   ├── QuestionNode.js    # 질문 노드 컴포넌트
│       │   └── WorkflowSettings.js # 설정 패널
│       └── utils/
│           ├── workflowUtils.js   # 워크플로우 유틸리티
│           └── csvUtils.js        # CSV 처리 유틸리티
├── docs/                  # 문서화
├── example_questions.csv  # CSV 업로드 예제
└── CLAUDE.md             # 이 가이드 파일
```

## 🛠 개발 환경 설정

### 서버 실행
```bash
# 백엔드 (Django)
source venv/bin/activate
python manage.py runserver 8001

# 프론트엔드 (React)
cd frontend
PORT=3001 npm start
```

### 접속 URL
- **프론트엔드**: http://localhost:3001
- **백엔드 API**: http://127.0.0.1:8001/api/

## 📊 데이터 구조

### 1. Workflow 모델 (Django)
```python
class Workflow(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    owner = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    workflow_data = models.JSONField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    version = models.IntegerField(default=1)
```

### 2. QuestionNode 데이터 구조 (React)
```javascript
{
  id: 'node_1',
  type: 'question',
  position: { x: 250, y: 100 },
  data: {
    title: '질문 제목',
    questionText: '질문 내용',
    questionType: 'mcq', // 'mcq' | 'open'
    questionNumber: 1,
    options: [
      {
        id: 'opt1',
        label: '선택지 텍스트',
        next_node_id: 'node_2',
        stop_survey: false
      }
    ]
  }
}
```

### 3. CSV 업로드 형식
```csv
질문번호,질문제목,질문내용,질문유형,선택지1,선택지2,선택지3,선택지4,다음질문번호1,다음질문번호2,다음질문번호3,다음질문번호4,종료1,종료2,종료3,종료4
1,연령대 확인,귀하의 연령대를 선택해주세요,mcq,20-29세,30-39세,40-49세,50세 이상,2,2,2,3,FALSE,FALSE,FALSE,FALSE
2,브랜드 인지도,다음 브랜드 중 알고 계신 것을 선택해주세요,mcq,브랜드 A,브랜드 B,브랜드 C,모르겠음,4,4,4,,FALSE,FALSE,FALSE,TRUE
```

## 🎨 UI/UX 디자인 시스템

### 색상 팔레트
```javascript
// 객관식 질문 (MCQ)
primary: '#10B981'    // 에메랄드 그린
light: '#ECFDF5'      // 연한 그린 배경
border: '#A7F3D0'     // 그린 테두리

// 주관식 질문 (Open)
primary: '#3B82F6'    // 블루
light: '#EFF6FF'      // 연한 블루 배경
border: '#BFDBFE'     // 블루 테두리

// 선택된 상태
selected: '#6366F1'   // 인디고
background: '#F8FAFC' // 연한 회색 배경
```

### 노드 스타일 가이드
```javascript
const modernNodeStyle = {
  background: '#FFFFFF',
  border: '1px solid #E5E7EB',
  borderRadius: '16px',
  padding: '20px',
  minWidth: '340px',
  maxWidth: '480px',
  boxShadow: '0 10px 25px rgba(0,0,0,0.08)',
  fontFamily: '-apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif',
  transition: 'all 0.2s ease-in-out'
};
```

## 🔧 주요 컴포넌트 가이드

### 1. FlowEditor.js - 메인 에디터
```javascript
// 새 노드 추가 (자동 배치 + 연결)
const addNode = (questionType) => {
  // 마지막 노드 아래 280px 간격으로 자동 배치
  // 이전 MCQ 노드의 첫 번째 옵션과 자동 연결
  // 질문번호 자동 할당 (nodes.length + 1)
}

// CSV 업로드 처리
const loadCSVFromFileHandler = () => {
  // CSV 파싱 → ReactFlow 노드/엣지 변환
  // 자동 배치 및 연결선 생성
}
```

### 2. QuestionNode.js - 질문 노드
```javascript
// 인라인 편집 시스템
const handleInlineEdit = (field) => {
  setInlineEditField(field); // 'title' | 'questionText'
  // 더블클릭 → input/textarea 전환
  // Enter: 저장, Escape: 취소
}

// 스마트 옵션 제안
const addOption = () => {
  // 질문 내용 키워드 분석
  // 연령, 만족도, 동의도, 빈도 패턴 인식
  // 적절한 선택지 자동 제안
}
```

### 3. WorkflowSettings.js - 설정 패널
```javascript
// CSV 업로드, 저장, 불러오기 기능
// 워크플로우 메타데이터 관리
// 통계 정보 표시 (노드 수, 연결 수 등)
```

## 🔄 주요 플로우

### 노드 생성 플로우
1. **버튼 클릭** → "📋 객관식 질문" 또는 "📝 주관식 질문"
2. **자동 배치** → 마지막 노드 아래 280px 간격
3. **자동 연결** → 이전 MCQ 노드의 첫 번째 옵션과 연결
4. **번호 할당** → 자동으로 순차 질문번호 부여

### 인라인 편집 플로우
1. **더블클릭** → 제목, 내용, 선택지 영역
2. **편집 모드** → input/textarea 필드로 전환
3. **저장** → Enter 키 또는 포커스 아웃
4. **취소** → Escape 키

### CSV 업로드 플로우
1. **파일 선택** → .csv 파일 업로드
2. **파싱** → 한국어 컬럼명 인식
3. **변환** → ReactFlow 노드/엣지 생성
4. **배치** → 자동 위치 및 연결 설정

## 📝 자주 사용하는 프롬프트 패턴

### UI 스타일 수정
```
❌ 나쁜 예: "노드를 예쁘게 만들어주세요"
✅ 좋은 예: "QuestionNode.js에서 노드 배경색을 흰색(#FFFFFF)으로, 테두리 반지름을 16px로 수정해주세요"

❌ 나쁜 예: "버튼 색깔 바꿔주세요"
✅ 좋은 예: "FlowEditor.js의 객관식 질문 버튼 배경색을 #10B981로 변경하고 hover 효과를 추가해주세요"
```

### 기능 추가/수정
```
❌ 나쁜 예: "편집 기능을 개선해주세요"
✅ 좋은 예: "QuestionNode.js에서 더블클릭시 모달창 대신 인라인 input으로 바로 편집 가능하도록 수정해주세요"

❌ 나쁜 예: "자동 저장 기능 추가해주세요"
✅ 좋은 예: "FlowEditor.js에서 노드 변경시 useEffect를 사용해 3초 후 자동으로 API 저장하는 기능을 추가해주세요"
```

### ✅ 완료된 Excel/CSV 업로드 기능
**요청**: 엑셀기반 데이터 업로드를 하고 수행하고 싶어요. 질문,보기, flow를 위한 예제 샘플을 만들어주실래요?

**구현 완료**:
- **예제 파일 생성**: `example_survey_excel.csv` (10개 질문, 객관식/주관식 혼합)
- **템플릿 파일**: `survey_template_excel.csv` (빈 템플릿)
- **Excel 지원 개선**: .xlsx, .xls 파일 인식 및 안내 메시지
- **UI 업데이트**: "📊 Excel/CSV 파일 불러오기" 버튼으로 변경
- **파일 검증**: 파일 확장자 자동 감지 및 오류 처리

### ✅ 완료된 기본값 설정 및 자동 연결 기능
**요청**: UI 에서 질문을 추가할때 보기 기본값을 세팅하고 연결한 이전 질문은 바로 전 질문번호에 연결해주면좋겠어

**구현 완료**:
- **기본 보기 설정**: 새 객관식 질문 추가시 5점 척도 기본 옵션 자동 생성
  - "매우 그렇다", "그렇다", "보통이다", "그렇지 않다", "전혀 그렇지 않다"
- **자동 연결 로직**: 이전 질문의 종료가 아닌 모든 옵션을 새 질문으로 자동 연결
- **주관식 연결**: 주관식 질문에서 다음 순서 노드로의 자동 연결선 생성
- **초기 노드 개선**: 더 적절한 기본 콘텐츠로 설문 시작 노드 업데이트

```

### 레이아웃 수정
```
❌ 나쁜 예: "선택지 배열을 바꿔주세요"
✅ 좋은 예: "QuestionNode.js 편집 모드에서 선택지 입력, 다음노드 선택, 종료 체크박스, 삭제 버튼을 한 줄(flexDirection: row)로 배열해주세요"
```

## 🐛 트러블슈팅 가이드

### 자주 발생하는 이슈들

#### 1. CORS 에러
```bash
# backend/settings.py 확인
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3001",
    "http://127.0.0.1:3001",
]
```

#### 2. 노드 연결 문제
```javascript
// workflowUtils.js의 generateEdgesFromOptions 함수 확인
// 타겟 노드 존재 여부 검증 로직
const targetExists = nodes.some(n => n.id === option.next_node_id);
```

#### 3. CSV 업로드 실패
```javascript
// csvUtils.js의 parseCSV 함수에서 인코딩 확인
reader.readAsText(file, 'UTF-8'); // UTF-8 명시적 지정
```

#### 4. 인라인 편집 안됨
```javascript
// QuestionNode.js에서 상태 관리 확인
const [inlineEditField, setInlineEditField] = useState(null);
// 'title' | 'questionText' | null
```

### 디버깅 방법
```javascript
// 노드 상태 확인
console.log('Current nodes:', nodes);
console.log('Current edges:', edges);

// 엣지 생성 확인
console.log('Generated edges:', generateEdgesFromOptions(nodes));

// CSV 파싱 결과 확인
console.log('Parsed CSV data:', csvData);
console.log('Converted nodes:', convertCSVToNodes(csvData));
```

## 🧪 테스트 체크리스트

### 기본 기능 테스트
- [ ] 새 노드 생성 (MCQ/Open)
- [ ] 노드 삭제 및 연결 정리
- [ ] 인라인 편집 (제목/내용)
- [ ] 옵션 추가/삭제/수정
- [ ] 노드 간 연결 생성/해제
- [ ] 워크플로우 저장/불러오기

### CSV 업로드 테스트
- [ ] 올바른 형식 CSV 업로드
- [ ] 잘못된 형식 처리
- [ ] 한국어 인코딩 처리
- [ ] 대량 노드 처리

### UI/UX 테스트
- [ ] 반응형 디자인
- [ ] 호버/포커스 효과
- [ ] 애니메이션 부드러움
- [ ] 접근성 (키보드 네비게이션)

## 📋 확장 가능성

### 단기 개선사항
- 노드 그룹핑 및 폴딩
- 워크플로우 버전 관리  
- 실행 결과 시뮬레이션
- 다크 모드 지원

### 중장기 개선사항
- 실시간 협업 편집
- 워크플로우 템플릿 시스템
- 고급 분석 도구
- 모바일 앱 지원

## 🚀 배포 가이드

### 로컬 개발환경
```bash
# Python 가상환경 설정
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Django 서버 실행
python manage.py runserver 8001

# React 개발 서버 실행
cd frontend
npm install
PORT=3001 npm start
```

### 프로덕션 배포 시 고려사항
- Django SECRET_KEY 환경변수 분리
- CORS 설정 프로덕션 도메인 추가
- 정적 파일 서빙 설정
- 데이터베이스 마이그레이션 관리
- HTTPS 인증서 설정

이 가이드를 참고하여 Survey Map 프로젝트를 효율적으로 수정하고 확장할 수 있습니다. 구체적인 수정사항이나 새로운 기능 요청시, 위의 프롬프트 패턴을 활용하여 명확하고 실행 가능한 지시를 제공해 주세요.