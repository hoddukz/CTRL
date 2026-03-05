<!-- Tag: docs -->
<!-- Path: /Users/hodduk/Documents/git/CTRL/docs/worklog.md -->

# CTRL Dashboard 워크로그

---

## 긴급 처리 필요
(없음)

## 오류/수정/추후 작업
- [ ] Gemini AI 요약 연동 (할당량/결제 문제로 보류)
- [ ] Home Assistant 연동 (VM 미가동 상태)
- [ ] Mac Studio SSH 모니터링 (미연결 상태)
- [ ] Docker 배포 테스트

---

## 2026-03-05 (수) — 초기 구축

### 프로젝트 구조
- 모노레포 구조 생성 (backend/ frontend/ docker/ docs/ scripts/)
- FastAPI 백엔드 + 단일 HTML SPA 프론트엔드
- pydantic-settings 기반 .env 설정, Docker 배포 준비 (docker-compose, nginx)
- .gitignore, .env.example, README, CLAUDE.md 작성

### 백엔드 (FastAPI)
- 날씨 API (OpenWeather) 라우터 구현
- 캘린더 API (iCal URL 방식) 라우터 구현 — Google OAuth에서 전환
  - 4개 iCal 소스 (개인 3개 + 한국 공휴일)
  - TTL 4시간 캐시 + 수동 싱크 엔드포인트
- 시스템 모니터링 라우터 (psutil, macOS /System/Volumes/Data 디스크 경로 보정)
- NAS 모니터링 라우터 (Synology DSM REST API — CPU/MEM/볼륨/Docker 컨테이너)
- Coinet 봇 API 프록시 라우터 (Phase 5 테스트봇, iMac 100.76.15.47:8775)
- AI 요약 라우터 (Gemini — 스켈레톤만, 할당량 문제로 보류)
- TTL 기반 인메모리 캐시 모듈

### 프론트엔드 (dashboard.html)
- Overview: 날씨/시스템/Coinet/일정 요약 카드
- Coinet: 실시간 봇 상태, 포지션, 손익 히스토리 (30초 자동갱신)
- System: MacBook 호스트 + Synology NAS 실시간 데이터 (30초 자동갱신)
- Calendar: iCal 동기화, 월별 달력, 멀티 도트, 캘린더별 색상 커스터마이징 (localStorage)
- Today: 오늘 일정 + 날씨 표시
- 한글화 완료 (하단 네비게이션 탭 제외)
- 다크/라이트 모드 지원

### 해결한 이슈
- Google OAuth PKCE "Missing code verifier" → iCal URL 방식으로 전환
- NAS 메모리 2048GB 표시 → API가 KB 단위, /1024 보정
- macOS 디스크 15.2GB 표시 → /System/Volumes/Data 경로 사용
- .env 미로딩 → pydantic-settings 절대경로 수정
- 캘린더 일정 미표시 → OAuth에서 iCal로 전환하여 해결
- 캘린더 날짜 폰트 미적용 → 미디어쿼리 오버라이드 수정

---

## 완료 항목
- [x] 프로젝트 구조 생성 및 기본 설정
- [x] OpenWeather 날씨 API 연동
- [x] Google Calendar iCal 연동 (4개 소스)
- [x] 호스트 시스템 모니터링 (psutil)
- [x] Synology NAS 모니터링 (DSM API)
- [x] Coinet 봇 API 프록시 연동 (Phase 5)
- [x] 프론트엔드 전체 UI 구현
- [x] 한글화
- [x] Coinet 봇 상태 판단 로직 — uptime 기반으로 변경 (status "unknown" 대응)
