---
title: "[Dreamhack] patch Write-Up"
date: 2026-12-04 21:09:00 +0900
categories: [CTF / Wargame, Reversing]
tags: [dreamhack, reversing, ida, patching, writeup]
toc: true
---

> Flag 위를 검은 선으로 덮어 그리는 GDI+ 함수를 `ret(0xC3)`로 패치해 가려진 Flag를 복구하는 문제입니다. (원본 작성일: 2026-12-01)

## 1. 문제 정보

| 항목 | 내용 |
| :--- | :--- |
| **플랫폼** | Dreamhack |
| **URL** | <https://dreamhack.io/wargame/challenges/49> |
| **분야** | Reversing |
| **파일** | `Patch.exe` (115KB) |

---

## 2. 분석

`Patch.exe`를 실행하면 창이 뜨는데, `DH{ }`만 보이고 가운데 부분이 검은 선들로 덮여 사각형처럼 보여 내용을 알 수 없었다.

![Patch.exe 초기 실행 화면](/assets/img/posts/dreamhack-patch-writeup/image2.png)

IDA로 코드를 살펴보니 `sub_1400032F0`이 `edx`(메시지 번호)를 `2`, `0Fh`와 차례로 비교해 분기하고 있었다. 윈도우 창 프로시저(`WndProc`)에서 화면을 다시 그릴 때 `WM_PAINT`(`0xF`) 메시지를 처리하므로 `0Fh` 분기가 그리기 루틴이라고 판단했다.

![sub_1400032F0 WM_PAINT 분기](/assets/img/posts/dreamhack-patch-writeup/image3.png)

`0Fh` 분기에서 `BeginPaint` 뒤에 호출되는 `sub_140002C40`을 디컴파일해 보니 `sub_140002B80`을 좌표만 바꿔 여러 번 호출한 뒤 다른 함수들을 차례로 호출하고 있었다.

![sub_140002C40 디컴파일 결과](/assets/img/posts/dreamhack-patch-writeup/image4.png)

`sub_140002B80`을 열어 보니 GDI+ 함수인 `GdipCreatePen1`로 펜을 만들고 `GdipDrawLineI`로 선을 긋는 함수였다.

![sub_140002B80 GDI+ 선 그리기 루틴](/assets/img/posts/dreamhack-patch-writeup/image5.png)

- `sub_140002B80`은 호출될 때마다 색 인자로 `-16777216`(부호 없는 값 `4278190080`, 즉 `0xFF000000` 불투명 검정)을 받았다.
- 뒤이어 호출되는 함수들이 같은 검은색으로 글자를 그리지만, `sub_140002B80`이 먼저 검은 선들로 덮어버려 글자가 보이지 않는 구조다.

---

## 3. 패치

`sub_140002B80`은 `sub_140002C40`에서 여러 번 호출되므로 호출 지점을 모두 `nop` 처리하기보다 **함수 진입부 첫 바이트를 `ret`(`0xC3`)으로 바꾸기**로 했다.
- 첫 명령이 `mov [rsp+arg_8], rbx`(`48 ...`)이고 그 뒤에 `push`와 `sub rsp, 50h`가 이어지므로, 스택이 변하기 전인 **첫 바이트 `48`을 `C3`으로 패치**하면 안전하게 바로 반환된다. (`sub_140002B80`의 반환값을 쓰는 곳도 없음)

![IDA Patch Bytes 창](/assets/img/posts/dreamhack-patch-writeup/image6.png)

IDA의 **Patch Bytes**에서 `0x140002B80`(파일 오프셋 `0x1F80`)의 첫 바이트 `48`을 `C3`으로 변경하고, **Apply patches to input file**로 `Patch.exe`에 저장했다.

---

## 4. 실행 결과

패치한 `Patch.exe`를 실행하니 가리던 검은 선이 사라지고 Flag가 나타났다.

### Flag (마우스를 올리면 확인 가능)

![패치 후 Flag 확인](/assets/img/posts/dreamhack-patch-writeup/image7.png){: .flag-spoiler }
