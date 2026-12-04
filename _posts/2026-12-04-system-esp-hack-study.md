---
title: "[Y-CERT 스터디] ESP핵으로 이해하는 프로세스 메모리 접근과 권한"
date: 2026-12-04 21:13:00 +0900
categories: [기술문서, System Hacking]
tags: [study, y-cert, system-hacking, memory, aslr]
toc: true
---

> Y-CERT 기초스터디 시스템해킹 발표 자료입니다. 게임 치트(ESP핵)를 예시로 가상 주소 공간 격리, OS의 프로세스 메모리 접근 권한(`OpenProcess` / `ReadProcessMemory` / `ptrace`), 그리고 ASLR을 통한 베이스+오프셋 개념을 정리했습니다.

## 발표 핵심 요약

### 1. ESP 레지스터 vs ESP핵
- **ESP 레지스터**: 스택의 맨 위를 가리키는 포인터 (`Extended Stack Pointer`)
- **ESP핵**: `Extra Sensory Perception`, 벽 너머 적의 위치를 화면에 표시하는 치트
- 이름은 같지만 전혀 다른 개념이며, ESP핵 역시 **프로세스 메모리 접근과 OS 권한**이라는 시스템 해킹 원리로 동작합니다.

### 2. 가상 주소 공간과 메모리 접근 원리
- 모든 프로세스는 OS(MMU)에 의해 **자기만의 가상 주소 공간**이 격리되어 있어, 다른 프로세스의 메모리를 그냥 읽을 수 없습니다.
- 디버거(`gdb`), 작업 관리자, 보안 도구처럼 다른 프로세스 메모리를 읽는 기능은 원래 OS가 제공하는 정당한 기능입니다.
  - **Windows**: `OpenProcess` → `ReadProcessMemory`
  - **Linux**: `ptrace`
- 접근 허용 여부는 게임이 아니라 **OS가 요청자의 권한(일반/관리자/디버그)과 대상 프로세스 보호 수준을 검사해 결정**합니다.
- 값 변조에는 쓰기 권한(`R+W`)이 필요하지만, 화면 표시만 하는 ESP핵은 **읽기 권한(`R`)**만 있으면 됩니다.

### 3. ASLR과 베이스 + 오프셋
- **ASLR** 때문에 실행할 때마다 프로세스의 메모리 배치가 무작위로 바뀝니다.
- 따라서 고정된 절대주소가 아니라 **`기준 주소(Base) + 고정 오프셋(Offset)`** 방식으로 목표 좌표를 추적합니다.

---

## 발표 자료 보기

<iframe src="/assets/files/study/system-esp-hack-study.pdf#toolbar=0" width="100%" height="620" style="border: 1px solid var(--border-color); border-radius: 8px;" title="ESP핵으로 이해하는 프로세스 메모리 접근과 권한"></iframe>
