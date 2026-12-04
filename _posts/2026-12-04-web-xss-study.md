---
title: "XSS 공격 흐름과 방어 방법"
date: 2026-12-04 21:15:00 +0900
categories: [기술문서, Web Hacking]
tags: [study, y-cert, web-hacking, xss, csp]
toc: true
---

XSS(Cross-Site Scripting)는 공격자 입력이 브라우저에서 스크립트로 실행되는 취약점입니다. 입력이 저장되는지, 응답에 바로 반영되는지, 브라우저의 JavaScript가 DOM에 넣는지에 따라 공격 흐름과 방어 지점이 달라집니다.

## XSS는 입력이 실행되는 경로로 나뉩니다

### Stored XSS

공격자가 작성한 댓글이나 게시글이 서버에 저장되고, 다른 사용자가 해당 페이지를 열 때 브라우저에서 실행되는 유형입니다. 저장된 값을 화면에 출력하는 지점에서 문맥에 맞게 인코딩해야 합니다.

### Reflected XSS

검색어 같은 요청 값이 서버 응답에 그대로 포함되어 실행되는 유형입니다. 사용자가 조작된 링크를 열면서 요청을 보내는 흐름이 흔한 예입니다. 요청 값을 HTML에 삽입할 때 안전하게 인코딩하고, 입력 형식을 검증해야 합니다.

### DOM-based XSS

서버 응답이 아니라 클라이언트 측 JavaScript가 URL Fragment(`#...`) 등 외부 데이터를 `innerHTML` 같은 위험한 DOM API에 넣으면서 발생합니다. 이 경우 공격 문자열이 서버로 전송되지 않을 수도 있으므로, 브라우저 코드의 **Source → Sink** 경로를 확인해야 합니다.

## 방어는 출력 문맥과 실행 지점을 기준으로 합니다

| 방어 방법 | 핵심 역할 | 대표 기술 |
| :--- | :--- | :--- |
| **출력값 인코딩** | 입력이 HTML이나 스크립트로 해석되지 않게 출력 문맥에 맞춰 변환 | HTML Entity Encoding, `textContent` |
| **HTML Sanitization** | HTML 입력이 꼭 필요할 때 허용되지 않은 태그·속성 제거 | DOMPurify, `sanitize-html` |
| **CSP** | 브라우저에서 실행할 스크립트 출처와 방식을 제한하는 추가 계층 | `Content-Security-Policy` |
| **입력값 검증** | 정해진 형식과 범위의 값만 허용 | Allowlist 기반 검증 |
| **Cookie 보안** | 스크립트에서 쿠키에 접근해 생길 수 있는 2차 피해 완화 | `HttpOnly` 속성 |

HTML이 아닌 텍스트를 넣을 때는 `innerHTML`보다 `textContent` 같은 안전한 DOM API를 사용합니다. 허용된 HTML이 필요한 경우에는 정화 라이브러리로 위험 요소를 제거합니다. CSP는 다른 방어를 대신하지 않고, 예상하지 않은 스크립트 실행을 제한하는 보조 계층입니다.

`HttpOnly`는 XSS 자체를 차단하지 않습니다. 스크립트가 쿠키를 읽지 못하게 해 세션 탈취 같은 2차 피해를 줄이는 설정입니다.

## 정리

세 유형 모두 신뢰할 수 없는 입력이 실행 가능한 문맥에 들어갈 때 문제가 됩니다. Stored·Reflected XSS는 서버 응답의 출력 지점을, DOM-based XSS는 브라우저의 Source → Sink 흐름을 점검하고, 출력 인코딩과 안전한 DOM API를 기본 방어로 적용해야 합니다.

---

## 원본 발표자료

[PDF 다운로드](/assets/files/study/web-xss-study.pdf)

<iframe src="/assets/files/study/web-xss-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="XSS 공격 흐름과 방어 방법 발표 자료"></iframe>
