---
title: "[Dreamhack] cube Write-Up"
date: 2026-12-04 19:58:00 +0900
categories: [CTF/Wargame, System Hacking]
tags: [dreamhack, system-hacking, chroot, shellcode, writeup]
---

> Y-CERT 동아리 활동으로 작성한 Dreamhack `cube` 문제 Write-Up입니다. (원본 작성일: 2026-11-16)

## 1. 문제

| 항목 | 내용 |
| :--- | :--- |
| **URL** | <https://dreamhack.io/wargame/challenges/216> |
| **문제 유형** | System hacking |
| **문제 내용** | 루트 권한으로 실행되는 서비스를 찾았습니다. 그러나, 큐브 안에 갇혀서 빠져나올 수가 없습니다. 큐브를 탈출하고 플래그를 획득하세요! |

---

## 2. 분석 도구 및 환경

| 도구명 | Version |
| :--- | :--- |
| **OS** | Windows 11 |
| **Chrome** | 157.0.8103.52 |
| **VS Code** | 1.145 |
| **Ghidra** | 12.1.4 |
| **Claude** | Sonnet 5.5 |

---

## 3. Write-Up

### 파일 확인

| 파일명 | 용량 | Timestamp |
| :--- | :--- | :--- |
| `cube` | 8.41KB | 2026-11-16 19:41:00 |

압축을 풀어 보니 `cube`와 `.DS_Store`라는 파일이 들어 있었다. `.DS_Store`는 macOS가 폴더 보기 설정을 저장하는 파일이라 문제와는 관계가 없어 보였다. 분석할 대상은 `cube` 하나뿐이었고, 소스 코드는 없었다.

![file cube 및 checksec 실행 결과](/assets/img/posts/cube/image2.png)
*그림 1. 리눅스에서 `file cube`와 `checksec --file=cube` 명령어를 실행하여 정보를 얻을 수 있었다.*

### 바이너리 분석 (Ghidra)

소스 코드가 없는 문제는 이번이 처음이라 어떻게 분석해야 할지 막막했다. 찾아보니 Ghidra라는 도구로 바이너리를 열어 C와 비슷한 코드로 볼 수 있다는 것을 이번에 처음 알게 되었다. Ghidra에 `cube`를 불러와 `main` 함수를 열어 보았다.

![Ghidra main 함수 디컴파일 결과](/assets/img/posts/cube/image3.png)
*그림 2. `main` 함수 디컴파일 결과*

`main`에서 `mmap`으로 메모리를 1KB(`0x400`바이트) 빌려온다. 권한 값 `7`은 읽기(4) + 쓰기(2) + 실행(1)이라 쓸 수도 있고 실행할 수도 있는 메모리다. NX가 켜져 있어도 프로그램이 직접 실행 권한을 준 메모리라서 막히지 않는다. 이 메모리에 `read`로 입력을 받고 그 주소를 그대로 호출하므로, 내가 보낸 기계어가 실행되는 구조라고 판단했다. 입력은 `0x50`(80)바이트만 받는다.

![Ghidra sandbox 함수 디컴파일 결과](/assets/img/posts/cube/image4.png)
*그림 3. `main`이 입력받기 전에 호출하는 `sandbox` 함수를 열어 보았다.*

이 문제의 `sandbox`는 `chroot("/home/cube/cube_box")`를 호출한다. 이렇게 하면 이 프로세스에게는 `/home/cube/cube_box`가 최상위 루트가 된다. `chroot`는 이처럼 프로세스가 볼 수 있는 범위를 한 디렉토리 안으로 제한하는 함수라고 한다. 그래서 이 프로세스는 `cube_box` 밖에 있는 파일을 경로로 열 수 없다.

하지만 `chroot`는 최상위 루트만 바꾸고, 지금 위치인 작업 디렉토리(`cwd`)는 바꾸지 않는다. `cwd`는 터미널 프롬프트에 보이는 경로가 가리키는 곳이다.
예를 들어 지금 내 터미널의 프롬프트는 `tea15@TEABOOK:/mnt/c/.../ctf/cube$`이고, `cwd`가 최상위 루트이면 `tea15@TEABOOK:/$`처럼 보인다.

그래서 보통은 `chroot` 바로 뒤에 `chdir("/")`를 호출해 `cwd`도 `cube_box` 안으로 옮긴다고 한다. 그런데 `sandbox`에는 `chdir("/")`가 없다. 그래서 `cwd`는 `cube_box` 밖에 그대로 남아 있을 것이라고 예상했다.

`..`로 위 디렉토리에 올라가는 것은 `cube_box` 안에서 밖으로 나가려 할 때만 막힐 것이므로, `cwd`가 이미 밖에 있다면 `chdir("..")`로 올라가는 것은 막히지 않을 것 같았다. 그렇다면 `chdir("../../..")`처럼 `..`을 이어 쓰면 `cwd`를 한 번에 원래의 최상위 루트까지 올릴 수 있다.

그 상태에서 `chroot(".")`를 호출하면 점(`.`)이 가리키는 곳, 즉 원래의 최상위 루트가 다시 이 프로세스의 최상위 루트가 될 것이라고 생각했다. `chroot`는 `root` 권한이 있어야 호출할 수 있는데 서비스가 `root`로 실행되므로 이 호출도 가능하다.

### Exploit 작성 및 실행

![exploit 코드 작성](/assets/img/posts/cube/image5.png)
*그림 4. exploit 코드 작성*

코드의 순서는 앞의 예상과 같다.
1. `shellcraft.chdir("../../../")`로 `cwd`를 위로 올리는데, `..`을 세 번 이어 쓴 경로라 한 번에 세 단계를 올라간다. 이것으로 `cwd`가 원래의 최상위 루트에 닿을 것이라고 생각했다.
2. 이어서 `shellcraft.chroot(".")`로 점(`.`)이 가리키는 곳, 즉 `cwd`를 이 프로세스의 최상위 루트로 삼는다.
3. 마지막으로 `shellcraft.execve("/bin/sh", 0, 0)`으로 쉘을 실행한다. `execve`는 지정한 프로그램을 실행하는 함수다.

`p.sendafter(b"shellcode: ", payload)`는 서버가 `Give me shellcode: `를 출력한 뒤에 쉘코드를 보내고, `p.interactive()`는 얻은 쉘과 직접 대화하게 해 준다.

![쉘 획득 및 루트 권한 확인](/assets/img/posts/cube/image6.png)
*그림 5. 코드를 실행하여 쉘이 열렸고 `id`로 `root` 권한을 확인하였다. `ls`에서 시스템 전체의 디렉토리가 보여서 원래의 최상위 루트로 돌아온 것을 알 수 있었다.*

이제 `/home/cube` 디렉토리 안에서 `flag` 파일을 찾으면 된다.

![flag 파일 확인](/assets/img/posts/cube/image7.png)
*그림 6. `flag` 파일을 찾을 수 있었다.*

---

## 4. Flag

![획득한 Flag](/assets/img/posts/cube/image8.png)
