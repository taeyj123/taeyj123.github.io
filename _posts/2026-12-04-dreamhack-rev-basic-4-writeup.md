---
title: "[Dreamhack] rev-basic-4 Write-Up"
date: 2026-12-04 21:08:00 +0900
categories: [CTF / Wargame, Reversing]
tags: [dreamhack, reversing, ida, bitwise, writeup]
toc: true
---

> 각 바이트의 상위 4비트와 하위 4비트를 스왑(nibble swap)해 비교하는 리버싱 문제입니다. (원본 작성일: 2026-11-24)

## 1. 문제 정보

| 항목 | 내용 |
| :--- | :--- |
| **플랫폼** | Dreamhack |
| **URL** | <https://dreamhack.io/wargame/challenges/18> |
| **분야** | Reversing |
| **파일** | `chall4.exe` (11KB) |

---

## 2. 분석

`chall4.exe`를 IDA로 열어 `main`을 확인해 보니 `sub_140001000`의 값이 0이 아니면 `Correct`, 0이면 `Wrong`이 출력되었다.

![main 함수 분기](/assets/img/posts/dreamhack-rev-basic-4-writeup/image2.png)

`sub_140001000` 함수를 디컴파일해 확인한 코드는 다음과 같다.

```c
__int64 __fastcall sub_140001000(__int64 a1)
{
  int i; // [rsp+0h] [rbp-18h]

  for ( i = 0; (unsigned __int64)i < 0x1C; ++i )
  {
    if ( ((unsigned __int8)(16 * *(_BYTE *)(a1 + i)) | ((int)*(unsigned __int8 *)(a1 + i) >> 4)) != byte_140003000[i] )
      return 0;
  }
  return 1;
}
```

- `0`부터 `27`(`0x1C` 미만)까지 각 문자를 검사한다.
- `(16 * ch) | (ch >> 4)`는 한 바이트의 앞 4비트와 뒤 4비트를 서로 바꾸는 연산이다(예: `0x41` → `0x14`).
- 마지막 28번째 비교는 `byte_140003000`의 끝 값 `0`과 입력 끝의 널 문자를 비교하므로 입력은 27글자여야 한다.

---

## 3. 풀이

`byte_140003000` 데이터를 확인해 보니 `24h, 27h, 13h, 2 dup(0C6h), 13h, 16h, 0E6h, 47h, 0F5h, ...` 형태로 저장되어 있었다(`2 dup(0C6h)`는 `0C6h`가 두 번 반복된다는 의미).

![byte_140003000 데이터 확인](/assets/img/posts/dreamhack-rev-basic-4-writeup/image4.png)

비교 대상 값들의 앞 4비트와 뒤 4비트를 한 번 더 바꾸면 원래 입력이 나온다.
- `0x24` → `0x42` (`'B'`)
- `0x27` → `0x72` (`'r'`)
- `0x13` → `0x31` (`'1'`)
- `0xC6` → `0x6C` (`'l'`)

27개 값을 모두 변환하면 `Br1ll1ant_bit_dr1bble<<>>`가 나온다.

---

## 4. 실행 결과

### Flag (마우스를 올리면 확인 가능)

`DH{Br1ll1ant_bit_dr1bble<<>>}`{: .flag-spoiler }

![인증 성공 화면](/assets/img/posts/dreamhack-rev-basic-4-writeup/image5.png){: .flag-spoiler }
