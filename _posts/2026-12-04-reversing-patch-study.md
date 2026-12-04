---
title: "[Y-CERT 스터디] 리버싱의 꽃, 패치"
date: 2026-12-04 21:12:00 +0900
categories: [기술문서, Reversing]
tags: [study, y-cert, reversing, patching, ida]
toc: true
---

> Y-CERT 기초스터디 리버싱 발표 자료입니다. Dreamhack `rev_basic_4`(`chall4.exe`)를 대상으로, 바이트 2개(`74 0F` → `90 90`)만 수정해 `Wrong`을 `Correct`로 바꾸는 파일 패치 원리를 정리했습니다.

## 발표 핵심 요약

### 1. 패치(Patch)란?
- 실행 파일 속 바이트(기계어)를 직접 수정해 프로그램의 동작을 바꾸는 작업입니다.
- **파일 패치**: `.exe` 파일 자체를 수정해 저장 (IDA의 `Apply patches to input file`)
- **메모리 패치**: 실행 중 메모리에 올라간 코드만 일시적으로 수정

### 2. 분기문과 어셈블리 원리
IDA에서 `main` 함수의 `if` 분기문은 어셈블리로 다음 두 줄에 해당합니다.

```asm
85 C0        ; test eax, eax        (검사 결과가 0인가?)
74 0F        ; jz short loc_...     (0이면 Wrong으로 점프)
```

- `75 0F` (`jnz`)로 바꾸면 조건이 반대로 뒤집힙니다.
- `90 90` (`nop`, `nop`)으로 바꾸면 점프 자체가 사라져 무엇을 입력해도 `Correct` 분기로 내려갑니다.

### 3. 실전 패치 시 주의할 점
1. **같은 길이 유지**: 기존 명령(`74 0F`, 2바이트)과 길이를 맞추고 남는 자리는 `NOP(0x90)`으로 채웁니다.
2. **메모리 주소 ≠ 파일 오프셋**: IDA 가상 주소(`0x140001185`)와 실제 파일 오프셋(`0x585`)이 다름을 구분해야 합니다.
3. **실제 파일에 반영**: IDA 내부 DB만 수정한 뒤 `Edit > Patch program > Apply patches to input file`로 저장해야 실행 파일에 반영됩니다.

---

## 발표 자료 보기

<iframe src="/assets/files/study/reversing-patch-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="리버싱의 꽃, 패치 발표 자료"></iframe>
