---
title: "[Dreamhack] file-download-1 Write-Up"
date: 2026-12-04 21:07:13 +0900
categories: [CTF / Wargame, Web Hacking]
tags: [dreamhack, web-hacking, writeup]
toc: true
---

## 문제

- URL: https://dreamhack.io/wargame/challenges/37
- File Download 취약점이 있는 웹 서비스에서 플래그를 획득하는 문제다.

## 분석 및 풀이

업로드 처리에서는 파일 이름의 `..`을 차단하지만, `/read`는 요청의 `name`을 경로에 붙여 파일을 연다.

```python
filename = request.args.get('name', '')
with open(f'{UPLOAD_DIR}/{filename}', 'rb') as f:
    data = f.read()
```

메모를 하나 업로드한 뒤 주소의 메모 이름 `test1`을 `../flag.py`로 바꾸어 플래그를 확인했다.

### Flag (마우스를 올리면 확인 가능)

![Flag](/assets/img/posts/dreamhack-file-download-1/image5.png){: .flag-spoiler }
