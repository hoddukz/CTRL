# CTRL — Personal Dashboard
## 프로젝트 작업 명세서 v1.0
> 작성일: 2026-03-05 · 작성자: Dongwon · 상태: 프로토타입 완료

---

## 1. 프로젝트 개요

### 1.1 목적
개인 인프라(NAS, Mac Studio), 암호화폐 자동매매 봇(Coinet), 홈어시스턴트, 날씨/일정을 하나의 웹 대시보드에서 통합 모니터링한다. Tailscale VPN으로 외부 포트 오픈 없이 어디서든 안전하게 접근한다.

### 1.2 기술 스택

| 항목 | 선택 | 비고 |
|------|------|------|
| UI | Single-file HTML/CSS/JS | PWA 지원, 별도 빌드 불필요 |
| 폰트 | Plus Jakarta Sans + JetBrains Mono | Google Fonts CDN |
| 네트워크 | Tailscale | 내부망 전용, 무료 플랜 |
| 배포 | NAS Docker (nginx) | Synology DSM 7.2 |
| 모바일 | PWA (iPad / iPhone) | Bottom nav, safe-area 지원 |
| 다크모드 | prefers-color-scheme | 라이트 테마 자동 전환 |

### 1.3 접근 구조
```
NAS Docker → nginx-proxy → Tailscale IP → 브라우저 / PWA
```
- 외부 포트 오픈 없음
- 로그인 불필요 (Tailscale 인증으로 대체)
- 모든 API 호출은 서버사이드 프록시 경유

---

## 2. 페이지별 구현 명세

### 2.1 Overview

전체 시스템 상태를 한눈에 파악하는 메인 페이지. 카드 클릭 시 해당 세부 페이지로 이동.

**상단 3개 카드**

| 카드 | 표시 내용 | 데이터 소스 |
|------|-----------|-------------|
| Coinet · Bot | 봇 상태, Unrealized PnL, Today PnL, 포지션 수 | Coinet REST API |
| System | NAS/Mac Studio CPU·MEM·DISK/TEMP 미니 스탯 | DSM API, SSH |
| Today | 날씨·기온·5일 예보 (안산시) | OpenWeather API |

**하단 3개 카드**

| 카드 | 표시 내용 | 데이터 소스 |
|------|-----------|-------------|
| Open Positions | 포지션별 심볼·Side·PnL 요약 | Coinet REST API |
| Home | 방별 온도·습도 4개 | Home Assistant API |
| Today's Schedule | 당일 일정 + 다음 일정까지 남은 시간 | Google Calendar API |

**기타**
- 알림 배너: 디스크 사용량 임계값 초과, 봇 다운 등 조건부 표시 (데이터 연동 시 구현)
- 모바일 레이아웃:
  - 상단: Coinet + System 2컬럼 → Today 전체 너비
  - 하단: Positions + Home 2컬럼 → Schedule 전체 너비

---

### 2.2 Coinet

암호화폐 자동매매 봇 전용 모니터링 페이지.

**상단 요약 스탯 (4개)**

| 카드 | 내용 |
|------|------|
| Bot Status | RUNNING/STOPPED + uptime |
| Open Positions | 포지션 수, LONG/SHORT 분류 |
| Total Unrealized | 전체 미실현 손익 |
| Today PnL | 당일 실현 손익 + 승률 |

**포지션 테이블 (데스크탑 11컬럼)**

```
Symbol | Side | Size | Entry Val. | Curr. Val. | Entry | Current | Liq. | PnL | Duration | Close
```

**포지션 카드 (모바일)**

`grid-template-areas` 기반 구조:
```
[심볼]          [SHORT/LONG]
[현재가 — 크게         ]
[PnL + %]   [보유시간]
[Close 버튼 — 전체너비]
```

**하단 카드**

| 카드 | 내용 |
|------|------|
| PnL History (7d) | Sparkline 바 차트 + realized / 7d total / win rate |
| Bot Status | Uptime / Cycle / PriceWatcher 상태 / Last signal / API calls / Errors |

**참고사항**
- Close 버튼: 개별/전체 모달 확인 후 API 호출 (미구현)
- PriceWatcher: 10초 간격 SHORT 포지션 모니터링 데몬 — 봇에 구현 완료, 대시보드는 상태 표시만

---

### 2.3 System

NAS, Mac Studio 두 기기의 리소스 및 Docker 컨테이너 모니터링.

**NAS 카드**

| 항목 | 내용 | 데이터 소스 |
|------|------|-------------|
| 시스템 스탯 | CPU / Memory / Disk / Network ↑↓ | Synology DSM REST API |
| Docker 컨테이너 | coinet / homeassistant / dashboard / nginx-proxy / matdam-dev | Docker Engine API |
| Restart 버튼 | 개별 컨테이너 재시작 | Docker Engine API |

**Mac Studio 카드**

| 항목 | 내용 | 데이터 소스 |
|------|------|-------------|
| 기본 스탯 | CPU / Memory / Disk / Network ↑↓ | SSH + top |
| 추가 스탯 | CPU Temp / GPU / Swap / Fan RPM | SSH + sensors |

**기타**
- 모바일: `system-stats-grid` 4열 → 2열 자동 전환

---

### 2.4 Home

Home Assistant 연동 스마트홈 제어 페이지.

| 영역 | 내용 | 데이터 소스 |
|------|------|-------------|
| Room Sensors | 거실 / 침실 / 서재 / 주방 온도·습도 카드 | HA WebSocket API |
| Lighting | 방별 조명 토글 스위치 | HA service call |
| Devices | 현관 도어락 / 에어컨 2대 / Aqara G5 Pro 카메라 | HA entity state |

> 현재 목업 데이터. 실제 HA WebSocket 연동 후 실시간 업데이트 예정.

---

### 2.5 Today

캘린더, 일정, 날씨를 통합한 일상 페이지.

| 영역 | 내용 | 데이터 소스 |
|------|------|-------------|
| Calendar | 월간 달력, 날짜 클릭 시 일정 필터, 이전/다음 월 이동 | Google Calendar API |
| Schedule | 선택 날짜의 이벤트 목록 (시간·장소·소요시간) | Google Calendar API |
| Weather | 현재 날씨, WIND/HUMIDITY/HIGH/LOW, AI 요약, 5일 예보 | OpenWeather API |
| AI Summary | 날씨 데이터 기반 자연어 코멘트 | Anthropic Claude API |

**레이아웃**
- 데스크탑: 달력+스케줄(좌) / 날씨(우) 2컬럼, 날씨 카드 높이 자동 맞춤 (`align-items: stretch`)
- 모바일: 달력 → 스케줄 → 날씨 세로 스택

---

## 3. API 연동 계획

| API | 용도 | 우선순위 |
|-----|------|----------|
| Coinet REST API | 봇 상태, 포지션, PnL, 매매 기록 | 🔴 최우선 |
| Synology DSM API | NAS CPU/MEM/DISK/Network | 🔴 최우선 |
| Docker Engine API | 컨테이너 목록, 상태, Restart | 🔴 최우선 |
| Home Assistant WS | 온도·습도 센서, 조명·기기 제어 | 🟡 2순위 |
| OpenWeather API | 현재 날씨, 5일 예보 | 🟡 2순위 |
| Google Calendar API | 일정 목록, 날짜별 필터 | 🟡 2순위 |
| Anthropic Claude API | 날씨 AI 요약 생성 | 🟢 3순위 |
| SSH (Mac Studio) | CPU Temp, Fan RPM, GPU 사용률 | 🟢 3순위 |

**보안 원칙**
- 모든 API 키는 서버사이드 환경변수로 관리
- 클라이언트 JS에 키 노출 금지
- 대시보드 백엔드 서버가 프록시 역할 수행

---

## 4. 구현 로드맵

### Phase 1 — 백엔드 API 서버 구축
NAS Docker에 경량 API 서버 (FastAPI 또는 Express) 배포.

| 태스크 | 내용 | 예상 시간 |
|--------|------|-----------|
| `/api/coinet` | Coinet 봇 상태 + 포지션 데이터 프록시 | 2h |
| `/api/system` | DSM API + Docker API 통합 | 3h |
| `/api/weather` | OpenWeather 캐싱 (10분 TTL) | 1h |
| `/api/calendar` | Google Calendar OAuth + 이벤트 목록 | 3h |
| `/api/home` | HA WebSocket → REST 변환 | 2h |

### Phase 2 — 대시보드 실데이터 연동
현재 목업 데이터를 `fetch()` 호출로 교체. 자동 갱신 인터벌 설정.

| 페이지 | 갱신 주기 | 비고 |
|--------|-----------|------|
| Coinet | 30초 | PriceWatcher와 동기화 |
| System | 60초 | Docker 상태 포함 |
| Home | 30초 | HA 실시간 push 고려 |
| Weather | 10분 | 캐시 활용 |
| Calendar | 5분 | 변경 없으면 캐시 유지 |

### Phase 3 — 고도화

| 기능 | 내용 | 우선순위 |
|------|------|----------|
| PWA 설치 | manifest.json + Service Worker 캐싱 | 🟡 |
| Push 알림 | 봇 포지션 오픈/클로즈, 디스크 경고 | 🟡 |
| Coinet Close API | 개별/전체 포지션 청산 버튼 연동 | 🔴 |
| HA 기기 제어 | 조명 토글, 에어컨 on/off 실제 동작 | 🟡 |
| PnL 차트 | Sparkline → 실제 7일 누적 데이터 | 🟢 |
| Mac Studio SSH | 온도/팬 데이터 자동화 스크립트 | 🟢 |

---

## 5. 현재 프로토타입 상태

### 5.1 완료 항목

| 항목 | 상태 | 비고 |
|------|------|------|
| 전체 페이지 5개 라우팅 | ✅ | JS 기반 SPA |
| 다크/라이트 모드 | ✅ | prefers-color-scheme |
| PWA 메타태그 | ✅ | apple-mobile-web-app-capable |
| 반응형 레이아웃 | ✅ | 모바일 / 태블릿 / 데스크탑 |
| 사이드바 + 하단 탭 | ✅ | 화면 크기별 자동 전환 |
| 포지션 테이블 (데스크탑) | ✅ | 11컬럼 |
| 포지션 카드 (모바일) | ✅ | grid-template-areas |
| 시스템 카드 NAS/Mac Studio | ✅ | 기기별 분리 구조 |
| 월간 달력 (인터랙티브) | ✅ | 날짜 클릭 일정 필터 |
| AI 날씨 요약 UI | ✅ | 목업 텍스트 |
| Close 확인 모달 | ✅ | API 미연동 |
| 실제 데이터 연동 | ❌ | Phase 1~2 예정 |
| Push 알림 | ❌ | Phase 3 예정 |

### 5.2 파일 정보

| 항목 | 내용 |
|------|------|
| 파일명 | `dashboard.html` |
| 규모 | 약 1,850줄 (CSS ~700 / HTML ~800 / JS ~350) |
| 배포 방식 | NAS Docker nginx 정적 파일 서빙 |
| 테스트 환경 | MacBook Chrome / iPad Safari / iPhone Safari |

---

*CTRL Dashboard — Dongwon Personal Project*
