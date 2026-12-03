# 멀티턴 면접 챗봇

Solar Mini 4 API와 Python `while`문으로 동작하는 터미널 프로그램입니다.
OpenAI 호환 API 클라이언트와 `.env` 로더만 사용합니다.

## 실행

저장소 루트에서 실행합니다. `uv sync`가 `uv.lock`에 고정된 패키지를 `.venv`에 설치합니다.
가상환경을 별도로 활성화할 필요는 없습니다.

```powershell
uv sync
uv run python interview/chat.py
```

`../sesac-day02/.env`의 `UPSTAGE_API_KEY`를 읽습니다. 키를 복사하거나 코드에 저장하지 않습니다.
이미 설정된 환경 변수 `UPSTAGE_API_KEY`가 있으면 그 값을 우선합니다.
파일 위치를 기준으로 경로를 계산하므로 실행 폴더가 달라도 작동합니다.

1. 지원 직무를 입력합니다. 빈 입력은 `신입 개발자`입니다.
2. 자기소개 후 면접관의 질문에 답변합니다.
3. `피드백`을 입력하면 지금까지의 답변에 대한 총평을 요청합니다.
4. `종료`, `exit`, `quit` 또는 Ctrl+C로 끝냅니다.

대화 이력은 실행 중 메모리에만 보관하며 매 API 요청에 함께 보냅니다.
종료 후 이력은 사라집니다. API 호출에는 사용 요금이 발생할 수 있습니다.

## 관련 테스트

```powershell
uv run python -m unittest discover -s interview -v
```

대화 이력 유지, 빈 입력 및 종료, 연결 실패 후 이력 유지, EOF 종료를 확인합니다.
자동 테스트는 외부 API를 대체하므로 사용 요금이 발생하지 않습니다.

## 공식 문서

- [Chat completions API](https://console.upstage.ai/api/chat)
- API 주소: `https://api.upstage.ai/v1/chat/completions`
- 모델: `solar-mini-4`
- `system`, `user`, `assistant` 역할의 `messages`를 보내며 `choices[0].message.content`를 읽습니다.
