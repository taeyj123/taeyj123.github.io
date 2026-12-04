---
title: "리버싱의 꽃, 패치"
date: 2026-12-04 21:12:00 +0900
categories: [기술문서, Reversing]
tags: [study, y-cert, reversing, patching, ida]
toc: true
---

Dreamhack `rev_basic_4`의 `chall4.exe`를 살펴보며 파일 패치의 원리를 정리합니다. 분기 명령을 이루는 바이트 두 개(`74 0F`)를 `90 90`으로 바꾸면 실행 결과가 `Wrong`에서 `Correct`로 달라집니다.

## 패치란 무엇인가?

실행 파일은 명령어와 데이터가 바이트로 저장된 파일입니다. 패치는 이 바이트를 직접 바꿔 프로그램의 동작을 수정하는 작업입니다. 소스 코드가 없어도 실행 파일을 분석해 바꿀 위치를 찾을 수 있습니다.

파일 자체를 수정해 저장하는 **파일 패치**와, 실행 중 메모리에 올라간 코드만 바꾸는 **메모리 패치**가 있습니다. 여기서는 IDA에서 파일 패치를 적용합니다.

## `if`문은 어떻게 바이트가 될까?

문제 프로그램은 입력값을 검사한 뒤 결과에 따라 `Correct` 또는 `Wrong`을 출력합니다. IDA에서 확인한 분기 부분은 다음과 같습니다.

```asm
85 C0        ; test eax, eax
74 0F        ; jz short loc_... (검사 결과가 0이면 Wrong으로 점프)
```

`test eax, eax`가 검사 결과를 확인하고, `jz`는 결과가 0일 때 `Wrong` 출력 위치로 이동합니다. 이 명령을 `75 0F`(`jnz`)로 바꾸면 분기 조건이 반대로 됩니다. 발표에서 시연한 `90 90`은 두 바이트를 각각 `nop`으로 바꿔 점프를 없앱니다. 따라서 실행은 다음 명령으로 이어지고 `Correct` 분기로 내려갑니다.

## IDA에서 파일 패치 적용하기

1. 문자열 창에서 `Wrong`을 찾아 참조 위치를 따라가 `main`의 분기문을 확인합니다.
2. `Edit > Patch program > Change byte`에서 `74 0F`를 `90 90`으로 바꿉니다.
3. 이 변경은 우선 IDA 데이터베이스에만 적용됩니다. `Edit > Patch program > Apply patches to input file`을 선택해 실제 `chall4.exe`에 저장합니다.
4. 같은 입력으로 패치 전후 실행 결과를 비교해 변경을 확인합니다.

## 패치할 때 확인할 점

- **명령어 길이를 유지합니다.** 원래 분기 명령은 2바이트이므로 같은 길이의 바이트로 바꿉니다.
- **메모리 주소와 파일 오프셋을 구분합니다.** 발표 예시에서 IDA 주소 `0x140001185`는 파일의 오프셋 `0x585`에 대응합니다.
- **수정 내용을 파일에 저장했는지 확인합니다.** IDA 내부에서 바이트만 바꾸면 원본 실행 파일은 그대로입니다.

이 연습은 제공된 문제 파일이나 직접 만든 프로그램에서 진행해야 합니다. 타인의 프로그램을 무단으로 수정하거나 보호를 우회하면 약관 위반 또는 법적 문제가 될 수 있습니다.

---

## 원본 발표자료

[PDF 다운로드](/assets/files/study/reversing-patch-study.pdf)

<iframe src="/assets/files/study/reversing-patch-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="리버싱의 꽃, 패치 발표 자료"></iframe>
