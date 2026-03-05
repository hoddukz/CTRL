<!-- Tag: docs -->
<!-- Path: /Users/hodduk/Documents/git/CTRL/README.md -->

# CTRL — Personal Dashboard

NAS, Mac Studio, 암호화폐 봇(Coinet), 홈어시스턴트, 날씨/일정을 하나의 웹 대시보드로 통합 모니터링하는 프로젝트.

## 구조

```
CTRL/
├── frontend/          # Single-file HTML/CSS/JS 대시보드
├── backend/           # API 프록시 서버
├── docker/
│   ├── nginx/         # nginx 리버스 프록시 설정
│   └── api/           # 백엔드 Dockerfile
├── docs/              # 프로젝트 문서
│   └── work_order/    # 작업 명세서
└── scripts/           # 유틸리티 스크립트
```

## 기술 스택

| 항목 | 선택 |
|------|------|
| Frontend | Single-file HTML/CSS/JS (PWA) |
| Backend | FastAPI |
| Network | Tailscale VPN |
| Deploy | NAS Docker (nginx) |

## 접근 구조

```
NAS Docker -> nginx-proxy -> Tailscale IP -> Browser / PWA
```

- 외부 포트 오픈 없음
- Tailscale 인증으로 로그인 대체
- 모든 API 호출은 서버사이드 프록시 경유
