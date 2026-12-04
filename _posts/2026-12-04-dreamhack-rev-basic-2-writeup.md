---
title: "[Dreamhack] rev-basic-2 Write-Up"
date: 2026-12-04 21:07:00 +0900
categories: [CTF / Wargame, Reversing]
tags: [dreamhack, reversing, ida, writeup]
toc: true
---

> 4바이트 간격으로 저장된 문자열 배열 `aC`를 읽어 입력값과 비교하는 리버싱 문제입니다. (원본 작성일: 2026-11-23)

## 1. 문제 정보

| 항목 | 내용 |
| :--- | :--- |
| **플랫폼** | Dreamhack |
| **URL** | <https://dreamhack.io/wargame/challenges/16> |
| **분야** | Reversing |
| **파일** | `chall2.exe` (11KB) |

---

## 2. 분석

`chall2.exe`를 IDA로 열어 `main`을 확인해 보니 `sub_140001000`의 반환값에 따라 `Correct` 또는 `Wrong`이 출력되었다.

![main 함수 분기](/assets/img/posts/dreamhack-rev-basic-2-writeup/image2.png)

`sub_140001000` 함수를 디컴파일해 확인한 코드는 다음과 같다.

```c
__int64 __fastcall sub_140001000(__int64 a1)
{
  int i; // [rsp+0h] [rbp-18h]

  for ( i = 0; (unsigned __int64)i < 0x12; ++i )
  {
    if ( *(_DWORD *)&aC[4 * i] != *(unsigned __int8 *)(a1 + i) )
      return 0;
  }
  return 1;
}
```

- `0`부터 `17`(`0x12` 미만)까지 1씩 증가하며 `aC[4 * i]`와 입력 문자열 `a1[i]`를 비교한다.
- 마지막 비교는 `aC`의 끝 값 `0`과 입력 끝의 널 문자(`\0`)를 비교하므로 입력 길이는 17글자여야 한다.

---

## 3. 풀이

`aC` 주소로 이동해 데이터를 확인해 보니 문자가 4바이트 간격으로 하나씩 저장되어 있었다. (`aC[4 * i]`로 읽은 이유)

![aC 배열 데이터 확인](/assets/img/posts/dreamhack-rev-basic-2-writeup/image4.png)

여기에 있는 글자들을 하나로 모으면 `Comp4re_the_arr4y`가 된다.

---

## 4. 실행 결과

### Flag (마우스를 올리면 확인 가능)

`DH{Comp4re_the_arr4y}`{: .flag-spoiler }

![인증 성공 화면](/assets/img/posts/dreamhack-rev-basic-2-writeup/image5.png){: .flag-spoiler }
