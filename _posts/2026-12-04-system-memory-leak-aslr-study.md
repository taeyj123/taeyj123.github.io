---
title: "ASLR과 메모리 릭 — 주소를 숨기고 다시 알아내기"
date: 2026-12-04 21:14:00 +0900
categories: [기술문서, System Hacking]
tags: [study, y-cert, system-hacking, aslr, memory-leak]
toc: true
---

ASLR은 실행 때마다 메모리 주소를 바꾸고, 메모리 릭은 실행 중 노출된 주소를 알려줍니다. 두 개념을 함께 보면 주소 무작위화가 무엇을 막고, 주소 노출이 왜 그 보호를 약화하는지 이해할 수 있습니다.

## ASLR은 무엇을 바꾸나?

ASLR(Address Space Layout Randomization)은 프로세스의 메모리 배치를 실행할 때마다 무작위로 바꾸는 보호 기법입니다. 스택, 힙, 공유 라이브러리 `libc`의 시작 주소(Base)가 달라질 수 있습니다.

반면 같은 모듈 안에서 심볼 사이의 거리인 오프셋(Offset)은 유지됩니다. 이를 건물이 이동해도 건물 안에서 방까지의 거리는 같은 상황에 비유할 수 있습니다.

```text
실행마다 달라질 수 있는 값: base
모듈 내부에서 유지되는 거리: offset
주소 계산: base + offset
```

## 메모리 릭은 주소를 어떻게 드러내나?

메모리 릭(Memory Leak)은 프로그램이 의도하지 않은 메모리 값을 외부에 노출하는 상황을 말합니다. 발표 자료에서는 다음 경로를 예로 듭니다.

- 디버그 출력이나 포맷 스트링 문제로 주소가 출력에 섞이는 경우
- 경계를 벗어난 읽기(OOB Read)로 인접 메모리 값을 읽는 경우
- 초기화되지 않은 메모리가 재사용되어 이전 주소가 출력되는 경우

이런 노출로 모듈 내부 주소를 얻고, 그 주소가 속한 모듈의 오프셋을 알고 있다면 베이스를 계산할 수 있습니다.

```text
base = leaked_address - known_offset
```

## 두 개념을 함께 보면

ASLR은 주소를 미리 알기 어렵게 만들지만, 메모리 릭으로 실제 주소가 노출되면 그 보호 효과가 약해집니다. 주소와 오프셋 관계를 알면 `base = leaked_address - known_offset`으로 베이스를 구하고, `base + offset`으로 같은 모듈 안의 다른 주소를 계산할 수 있습니다.

---

## 원본 발표자료

[PDF 다운로드](/assets/files/study/system-memory-leak-aslr-study.pdf)

<iframe src="/assets/files/study/system-memory-leak-aslr-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="ASLR과 메모리 릭 발표 자료"></iframe>
