---
title: "[Y-CERT 스터디] ASLR과 메모리 릭 — 한 쌍으로 보기"
date: 2026-12-04 21:14:00 +0900
categories: [기술문서, System Hacking]
tags: [study, y-cert, system-hacking, aslr, memory-leak]
toc: true
---

> Y-CERT 기초스터디 시스템해킹 발표 자료입니다. 주소를 숨기는 방패인 **ASLR**과, 흘러나온 주소 하나로 실제 위치를 역산하는 **메모리 릭(Memory Leak)**의 관계를 정리했습니다.

## 발표 핵심 요약

### 1. ASLR (Address Space Layout Randomization)
- 프로그램 실행마다 스택, 힙, `libc` 같은 공유 라이브러리의 시작 주소(**Base**)를 무작위로 바꿉니다.
- 단, 한 영역 내부에서의 거리(**Offset**)는 고정되어 있으며 하위 12비트는 페이지 단위로 유지됩니다.
- 건물(`libc`)의 위치(`base`)는 매번 바뀌지만, 건물 안의 특정 층(`system()`의 `offset`)은 그대로인 것과 같습니다.

### 2. Memory Leak으로 ASLR 우회하기
실행 중 주소가 새어 나오는 대표적인 경로는 다음과 같습니다.
1. **출력에 섞여 나옴**: 디버그 출력이나 포맷 스트링 버그(`%p`)로 스택/라이브러리 주소 노출
2. **경계를 넘어 읽음**: OOB(Out-of-Bounds) Read로 인접 메모리의 주소 값 읽기
3. **초기화되지 않은 메모리**: 이전 주소 값이 지워지지 않은 채 재사용되어 그대로 출력

어느 경로든 **주소 하나**만 손에 넣으면 `base = leaked_addr - known_offset`으로 베이스 주소를 역산할 수 있고, 이후 필요한 함수/가젯 주소를 모두 계산할 수 있습니다.

---

## 발표 자료 보기

<iframe src="/assets/files/study/system-memory-leak-aslr-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="ASLR과 메모리 릭 발표 자료"></iframe>
