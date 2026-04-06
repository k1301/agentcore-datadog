# Enterprise Agent Backend

LangGraph + Amazon Bedrock을 사용한 기업용 업무 에이전트 백엔드

## 프로젝트 구조

```
enterprise-agent-backend/
├── agent.py              # LangGraph 에이전트 메인 코드
├── config.py             # 설정 관리
├── requirements.txt      # Python 의존성
├── .env.example         # 환경 변수 예시
└── README.md            # 이 파일
```

## 기능

- ✅ LangGraph + Bedrock Claude 기반 채팅 에이전트
- ⚠️ RAG 노드 (추가 예정)
- ⚠️ MCP 도구 노드 (헬프데스크 API 연결, 추가 예정)
- ⚠️ AG-UI 런타임 (추가 예정)

## 시작하기

### 1. 의존성 설치

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. 환경 변수 설정

```bash
cp .env.example .env
# .env 파일을 편집하여 AWS 설정 입력
```

### 3. 에이전트 실행

```bash
python agent.py
```

## AWS Bedrock 설정

Bedrock 사용을 위해 AWS 자격 증명이 필요합니다:

```bash
aws configure
```

또는 `.env` 파일에 설정:
```
AWS_REGION=us-east-1
AWS_PROFILE=default
```

## 개발 로드맵

- [x] 1단계: 기본 프로젝트 구조
- [x] 2단계: LangGraph + Bedrock 기본 에이전트 ✅
- [ ] 3단계: AG-UI 적용
- [ ] 4단계: Chainlit 프론트엔드
- [ ] 5단계: RAG 시스템 통합
- [ ] 6단계: MCP 도구 연결 (헬프데스크)
- [ ] 7단계: Datadog 모니터링
- [ ] 8단계: ECS 배포

## ⚙️ 중요: 환경 설정

### AWS 리전 설정
**반드시 US 리전을 사용해야 합니다** (Inference Profile 사용 시):

```bash
# 실행 시 환경변수 명시
AWS_DEFAULT_REGION=us-east-1 AWS_REGION=us-east-1 python agent.py
```

또는 `.env` 파일이 제대로 로드되도록 설정하세요.

### 사용 가능한 모델

현재 테스트된 모델:
- ✅ `us.anthropic.claude-3-haiku-20240307-v1:0` (작동 확인)
- ⚠️ Sonnet 4.x, Opus 4.x 모델은 Provisioned Throughput 필요
- ⚠️ Legacy 모델 (Claude 3 Sonnet)은 접근 불가

### 모델 비교 기능

여러 모델을 동시에 테스트하려면 `.env` 파일에:

```bash
COMPARE_MODELS=sonnet-4.6,haiku-3.5,opus-4.6
```

## 🧪 테스트 결과

**성공 사례:**
```
모델: Claude Haiku 3
질문: "안녕하세요! 간단히 자기소개 해주세요."
응답: "안녕하세요. 저는 AI 어시스턴트 Claude입니다..."
```

## 🔗 관련 프로젝트

- [IT Helpdesk API](https://github.com/k1301/simpleManageserver) - MCP 도구로 연결될 REST API
