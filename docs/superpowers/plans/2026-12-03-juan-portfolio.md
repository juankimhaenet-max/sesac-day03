# Juan Portfolio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** 승인한 Soft Chapters를 Vercel 배포 가능한 자기소개 정적 웹으로 구현한다.

**Architecture:** `portfolio/content.json`과 HTML 템플릿을 Node 기본 모듈로 합쳐 `dist/`에 출력한다. 방문자는 별도 JavaScript나 API 없이 소개와 링크를 사용할 수 있다.

**Tech Stack:** HTML, CSS, Node.js built-ins, JSON, node:test.

**Spec:** `docs/superpowers/specs/2026-12-03-juan-portfolio-design.md` (2026-12-03 사용자 승인)

## Global Constraints

- A 정적 웹 방식, Soft Chapters 디자인.
- 이름·나이·ESTJ·성격·취미·가치관·SeSAC와 제공 URL을 보존한다.
- 초기 프로젝트는 비우고 섹션을 숨긴다. 임의의 개인 이력은 만들지 않는다.
- 웹 파일은 `portfolio/`에 둔다. Python 코드와 CSV는 수정하지 않는다.
- 배포 산출물과 Vercel 설정·가이드를 제공한다. 실제 공개 배포는 이번 범위에 없다.

## Review Focus

1. 콘텐츠 특수문자로 HTML이 깨지거나 코드가 실행됨: 렌더러에서 텍스트·속성 이스케이프 테스트.
2. 프로젝트가 비어도 빈 제목/카드가 남음: 빈 배열이면 프로젝트 영역 자체가 없어야 함.
3. 프로젝트 링크·태그가 일부 생략됨: 제공 값만 정상 렌더링하며 undefined 출력 금지.
4. 좁은 화면·폰트 실패: 360/390/768/1440px 레이아웃과 서체 대체 확인.
5. 파일을 수정하고 빌드해도 다른 경로에 출력됨: cwd와 무관하게 프로젝트 dist 경로를 사용하고 브라우저에서 생성 HTML 확인.

## Files and tasks

### Task 1: 정적 콘텐츠 빌드

Files: `portfolio/content.json`, `portfolio/build.mjs`, `portfolio/render.mjs`, `portfolio/render.test.mjs`, `portfolio/package.json`, `portfolio/.gitignore`, `portfolio/index.template.html`.

Interface: `renderSite(content, template) -> string`; CLI `npm run build` generates `portfolio/dist/index.html` and copies CSS/favicon.

- [x] Node 기본 테스트로 빈 프로젝트·추가 프로젝트·특수문자·위험 URL 처리를 먼저 정의하고 실패 확인.
- [x] 승인한 내용의 JSON 및 Soft Chapters HTML 템플릿, 렌더러와 빌드 구현.
- [x] `npm test` 통과, `npm run build` 정상 출력 확인.

### Task 2: Soft Chapters 스타일

Files: `portfolio/styles.css`, `portfolio/favicon.svg`.

Interface: template classes and anchors `#top`, `#about`, `#values`, `#learning`, optional `#projects`.

- [x] 기준 목업의 Soft Chapters만 가져와 폰트·컬러·간격·이니셜 그래픽·SVG 장식 적용.
- [x] 페이지 메타데이터·키보드 포커스·skip link·reduced motion·모바일 배치 적용.
- [x] 브라우저에서 선택된 목업과 데스크톱 화면 비교, 모바일 360/390/768px 넘침·링크 확인.

### Task 3: 미리보기와 사용 안내

Files: `portfolio/preview.mjs`, `portfolio/README.md`, `portfolio/vercel.json`.

- [x] Node 기본 서버로 localhost 미리보기 제공. dist 외부 파일은 제공하지 않음.
- [x] 빌드·실행·콘텐츠 편집·프로젝트 추가·Vercel root/build/output 설정 안내.
- [x] 최종 테스트와 브라우저 앵커·외부 링크·JS 없이 콘텐츠 표시 확인.
- [x] 새 검토자가 전체 변경을 리뷰하고 중요한 발견 해결 후 관련 파일만 커밋.

## Execution ruling

사용자가 설계 승인과 구현 시작을 명시했다. 같은 세션에서 직접 실행하며 재승인 대기를 추가하지 않는다. 현재 폴더에 `portfolio/`를 두기로 한 승인 범위를 지키기 위해 worktree 이동 대신 별도 feature 브랜치에서 작업한다. 관련 테스트만 실행한다.
