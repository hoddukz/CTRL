# CTRL Dashboard Project

## 프로젝트 개요
개인 인프라 통합 모니터링 대시보드. 모노레포 구조.

## 디렉토리 구조
- `frontend/` — Single-file HTML/CSS/JS 대시보드 (dashboard.html)
- `backend/` — FastAPI 기반 API 프록시 서버
- `docker/nginx/` — nginx 리버스 프록시 설정
- `docker/api/` — 백엔드 Dockerfile
- `docs/work_order/` — 작업 명세서
- `scripts/` — 유틸리티 스크립트

## 기술 스택
- Frontend: Single-file HTML/CSS/JS, PWA, Plus Jakarta Sans + JetBrains Mono
- Backend: FastAPI (Python)
- Deploy: NAS Docker + nginx, Tailscale VPN
- Dark/Light: prefers-color-scheme 자동 전환

## 코딩 컨벤션
- 파일 생성 시 상단에 Tag/Path 주석 필수
- API 키는 서버사이드 환경변수로만 관리
- 클라이언트 JS에 키 노출 금지
