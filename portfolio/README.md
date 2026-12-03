# 김주안 포트폴리오 — Soft Chapters

자기소개, 성격, 취미, 가치관, 숙명여대 SeSAC 학습 경험을 담은 정적 웹입니다. HTML·CSS와 Node.js 기본 모듈을 사용하며 설치할 패키지는 없습니다.

## 실행

Node.js 22 이상이 필요합니다. PowerShell에서:

```powershell
cd C:\Users\ja961\sesac\sesac-day03\portfolio
npm run dev
```

브라우저에서 http://localhost:4173 을 엽니다. 종료는 `Ctrl+C`입니다.

내용을 수정한 뒤 `npm run build`를 실행하고 브라우저를 새로고침합니다. 별도 터미널에서 빌드해도 됩니다. 빌드된 파일만 미리 보려면 `npm run preview`를 실행합니다.

다른 포트가 필요하면 PowerShell에서 `$env:PORT = '4174'` 설정 후 `npm run dev`를 실행합니다.

## 내용 수정

`content.json`에서 이름·소개 문구·표시 나이·MBTI·취미·가치관·GitHub/Notion 주소·학습 항목을 바꿉니다. 나이는 자동 계산하지 않으며 `birthAndAge` 값을 직접 수정합니다. 줄바꿈 없는 일반 문자열로 작성하면 HTML에 안전하게 반영됩니다.

- 레이아웃: `index.template.html`
- 색상·간격·모바일 스타일: `styles.css`
- 파비콘: `favicon.svg`
- 캐릭터 이미지: `assets/juan-mascot.png`
- 자동 인사 애니메이션: `assets/juan-mascot-wave.png` (4열 × 2행, 8프레임)
- 캐릭터 움직임·정지 버튼: `mascot.js`, `styles.css`의 `mascot-*` 규칙
- 최종 결과물: `dist/` (빌드로 생성, Git 제외)

완성된 HTML에 콘텐츠가 들어가므로 방문자 브라우저에서 JavaScript를 끄거나 외부 폰트가 로드되지 않아도 소개와 링크를 사용할 수 있습니다. 캐릭터는 8프레임을 순서대로 재생해 자동으로 손을 흔들고 웃으며 인사합니다. 마우스를 올리면 인사 속도가 조금 빨라집니다. 애니메이션 이미지가 로드되기 전이나 로드에 실패하면 원본 캐릭터를 표시합니다.

페이지에는 부드럽게 흐르는 배경 빛, 스크롤에 따른 카드 등장, 장식 그래픽 회전, 마우스 위치에 반응하는 카드 기울기·빛 효과, 상단 읽기 진행 바가 있습니다. 프로필 카드의 ‘모션 멈추기’ 버튼으로 자동 모션을 함께 정지하거나 다시 켤 수 있습니다. 기기의 ‘동작 줄이기’가 켜져 있으면 자동 모션을 멈추고 원본 캐릭터를 표시합니다. JavaScript가 꺼져 있어도 콘텐츠와 원본 캐릭터가 그대로 보입니다.

## 프로젝트 추가

초기 `projects` 값은 `[]`이며 프로젝트 영역 자체가 표시되지 않습니다. 경험이 생기면 다음 형태로 추가합니다. 아래 항목은 입력 형식 예시이며 실제 사이트에 기본으로 표시되지 않습니다.

```json
"projects": [
  {
    "title": "프로젝트 이름",
    "summary": "만든 것, 맡은 역할과 배운 점을 적습니다.",
    "tags": ["Python", "LLM"],
    "repoUrl": "https://github.com/사용자/저장소",
    "demoUrl": "https://example.com"
  }
]
```

`title`과 `summary`를 입력합니다. `tags`, `repoUrl`, `demoUrl`은 생략 가능합니다. 링크는 `https://` 또는 `http://` 주소를 사용합니다. 저장 후 빌드하면 학습 영역 아래 프로젝트 카드가 생성됩니다.

## Vercel 배포 설정

저장소를 Vercel로 가져올 때 다음 값을 사용합니다.

| 항목 | 값 |
| --- | --- |
| Root Directory | `portfolio` |
| Framework Preset | Other |
| Build Command | `npm run build` |
| Output Directory | `dist` |
| Node.js | 22 이상 |
| 환경 변수 | 필요 없음 |

`vercel.json`에도 빌드 명령과 출력 폴더가 들어 있습니다. 별도 저장소로 `portfolio/` 내용만 옮겼다면 Root Directory는 저장소 루트로 지정합니다. 정적 호스팅에 올릴 파일은 `dist/` 내용입니다.

참고: [Vercel 프로젝트 설정](https://vercel.com/docs/project-configuration), [프로젝트 빌드 설정](https://vercel.com/docs/builds/configure-a-build).

Notion TIL의 공개 범위는 Notion에서 관리합니다. 이 웹은 제공한 주소를 연결하며 공유 설정을 변경하지 않습니다.

## 검증

```powershell
npm test
npm run build
```

테스트는 빈 프로젝트 처리, 프로젝트 추가, 특수문자 이스케이프, 외부 링크 검증, 템플릿 오타, 작은 본문의 명암비 및 미리보기 서버의 파일 제공 범위를 확인합니다.
