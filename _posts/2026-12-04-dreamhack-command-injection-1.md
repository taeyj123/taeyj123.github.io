---
title: "[Dreamhack] command-injection-1 Write-Up"
date: 2026-12-04 21:07:12 +0900
categories: [CTF / Wargame, Web Hacking]
tags: [dreamhack, web-hacking, writeup]
toc: true
---

## 문제

- URL: https://dreamhack.io/wargame/challenges/44
- 특정 Host에 ping 패킷을 보내는 서비스에서 Command Injection으로 `flag.py`의 플래그를 획득하는 문제다.

## 분석 및 풀이

`/ping`은 POST로 받은 `host`를 검증 없이 셸 명령에 넣어 실행한다.

```python
host = request.form.get('host')
cmd = f'ping -c 3 "{host}"'
try:
    output = subprocess.check_output(['/bin/sh', '-c', cmd], timeout=5)
    return render_template('ping_result.html', data=output.decode('utf-8'))
except subprocess.TimeoutExpired:
    return render_template('ping_result.html', data='Timeout !')
except subprocess.CalledProcessError:
    return render_template('ping_result.html', data=f'an error occurred while executing the command. -> {cmd}')

return render_template('ping.html')
```

입력값에 큰따옴표를 포함해 명령을 이어 붙일 수 있다. 브라우저 입력창은 `pattern="[A-Za-z0-9.]{5,20}"` 때문에 이를 막지만, 이는 클라이언트 측 필터다. 개발자 도구에서 `pattern` 속성을 제거하고 `8.8.8.8";ls"`를 입력해 파일 목록을 확인한 뒤, 같은 방식으로 `cat flag.py`를 실행했다.

### Flag (마우스를 올리면 확인 가능)

![Flag](/assets/img/posts/dreamhack-command-injection-1/image9.png){: .flag-spoiler }
