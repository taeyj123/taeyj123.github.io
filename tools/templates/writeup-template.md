---
title: "[Dreamhack] <문제명> Write-Up"
date: YYYY-MM-DD HH:MM:SS +0900
categories: [CTF/Wargame, System Hacking]
tags: [dreamhack, system-hacking]
toc: true
---

> 문제 핵심 한 줄 요약을 작성합니다.
{: .prompt-info }

## 1. 문제 정보

| 항목 | 내용 |
| :--- | :--- |
| **플랫폼** | Dreamhack |
| **URL** | <https://dreamhack.io/wargame/challenges/번호> |
| **분야** | System Hacking |

---

## 2. 분석

### 보호기법 및 파일 확인

```bash
$ file <binary>
$ checksec --file=<binary>
```

### 취약점 분석

핵심 로직과 취약점 원인을 설명합니다. 필요한 경우 디컴파일 코드나 소스코드를 코드 블록으로 첨부합니다.

```c
// 핵심 취약점 코드
```

---

## 3. 익스플로잇 설계

1. 공격 흐름 1단계
2. 공격 흐름 2단계

---

## 4. Exploit 코드

```python
#!/usr/bin/env python3
from pwn import *

# exploit code
```

---

## 5. 실행 결과

쉘 획득 또는 플래그 출력 결과를 첨부합니다. (**실제 Flag 문자열은 반드시 `DH{REDACTED}` 등으로 마스킹**)

```text
$ cat flag
DH{REDACTED}
```

---

## 6. 배운 점 / 참고

- 이번 문제에서 새로 익힌 개념이나 참고 자료를 정리합니다.
