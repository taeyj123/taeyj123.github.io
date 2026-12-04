---
title: "[Y-CERT 스터디] XSS 공격 흐름과 방어 방법"
date: 2026-12-04 21:15:00 +0900
categories: [기술문서, Web Hacking]
tags: [study, y-cert, web-hacking, xss, csp]
toc: true
---

> Y-CERT 기초스터디 웹해킹 발표 자료입니다. **Stored · Reflected · DOM-based XSS**의 공격 흐름과 유형별 핵심 방어 기법(Encoding, Sanitization, CSP, HttpOnly)을 정리했습니다.

## 발표 핵심 요약

### 1. XSS 3가지 유형
1. **Stored XSS**: 악성 스크립트가 서버(DB)에 저장되어 페이지를 여는 모든 사용자에게 실행 (예: 블로그 댓글)
2. **Reflected XSS**: 악성 스크립트가 URL/요청 파라미터에 실려 서버 응답에 반사되어 실행 (예: 검색창 링크 클릭)
3. **DOM-based XSS**: URL Fragment(`#...`) 등 클라이언트 측 데이터를 JavaScript가 `innerHTML` 같은 위험한 Sink에 삽입해 브라우저에서 실행 (서버 로그에 흔적이 남지 않음)

### 2. 주요 방어 기법

| 방어 방법 | 핵심 역할 | 대표 기술 |
| :--- | :--- | :--- |
| **출력값 인코딩** | HTML/Script로 해석되지 않도록 변환 | HTML Entity Encoding, `textContent` |
| **HTML Sanitization** | 허용되지 않은 태그·속성 제거 | DOMPurify, `sanitize-html` |
| **CSP** | 실행 가능한 Script 출처·방식 제한 | `Content-Security-Policy` |
| **입력값 검증** | 허용된 형식만 통과 | Allowlist 기반 검증 |
| **Cookie 보안** | XSS 발생 시 세션 쿠키 탈취 완화 | `HttpOnly` 속성 |

> `HttpOnly`는 XSS 자체를 막는 것이 아니라, `document.cookie` 접근을 차단해 세션 탈취라는 2차 피해를 줄이는 방어 계층입니다.

---

## 발표 자료 보기

<iframe src="/assets/files/study/web-xss-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="XSS 공격 흐름과 방어 방법 발표 자료"></iframe>
