# Blog Operations & Write-Up Guide (`taeyj123.github.io`)

이 문서는 `taeyj123.github.io` 블로그를 운영하는 AI 에이전트(Antigravity/Gemini 4 Hydrogen, Codex/GPT-6 Luna)와 작성자가 일관되고 효율적으로 글을 발행·관리하기 위한 표준 가이드입니다.

---

## 1. 블로그 시스템 구조

- **테마**: `jekyll-theme-chirpy` (`_config.yml` 기반)
- **배포**: `main` 브랜치 push → `.github/workflows/pages-deploy.yml` 실행 (`jekyll b` + `htmlproofer` 링크 검사 + GitHub Pages 배포)
- **URL 규칙**:
  - 포스트: `/posts/:title/`
  - 이미지: `/assets/img/posts/<slug>/`
- **제외 경로 (`exclude`)**: `docs/`, `tools/`는 빌드 결과(`_site`)에 포함되지 않음.

---

## 2. 에이전트 역할 분담 (경량·최적화 운영)

| 역할 | 담당 | 핵심 업무 |
| :--- | :--- | :--- |
| **Codex (GPT-6 Luna)** | 1차 변환·정리·반복 작업 | `.hwpx`/`.pdf` → 초안 변환, 템플릿 매핑, `validate_post.py` 실행 및 수정, 가이드 일괄 반영 |
| **Gemini 4 Hydrogen (Antigravity)** | 설계·심층 검수·트러블슈팅 | 블로그 구조/도구 개선, 복잡한 빌드/배포 해결, `[확인 필요]` 표시 글 및 고난도 글 최종 검수 |

- **불필요한 왕복 최소화**: 단순·명확한 글은 Codex가 변환 + `validate_post.py` 통과 + Flag 이미지 확인 후 바로 발행합니다. 원문 누락·모호한 기술 설명·Flag 유출 의심이 있을 때만 `[확인 필요]`를 달아 Gemini에게 검수를 넘깁니다.
- **추정/지어내기 금지**: 원문에 없는 설명, 코드, 참고 자료를 임의로 지어내어 보충하지 않습니다.

---

## 3. 카테고리 및 태그 표준

### 카테고리 (`categories`: 최대 2단계)
- 부회장 블로그의 분류처럼 **상위 분야 → 주제** 순서로 지정합니다.
- **CTF / Wargame Write-Up**:
  - `[CTF / Wargame, System Hacking]`
  - `[CTF / Wargame, Web Hacking]`
  - `[CTF / Wargame, Reversing]`
  - `[CTF / Wargame, Crypto]`
- **발표 자료·기술 정리** (Jekyll/Chirpy는 다른 대분류 아래에 같은 소분류 이름이 있으면 카운트와 페이지가 합쳐지므로 소분류 이름을 겹치지 않게 분리합니다):
  - `[기술문서, 시스템 보안]`
  - `[기술문서, 웹 보안]`
  - `[기술문서, 리버싱]`
  - 필요하면 주제에 맞는 하위 카테고리를 추가합니다 (예: `Cloud Computing`, `Linux`).
- **그 외 분야**는 사이트에서 쓰는 상위 이름을 유지합니다: `[BugBounty]`, `[개발]`, `[공모전 / 자격증]`, `[논문 / 컨퍼런스]`, `[진로]`.
- **인코딩 주의**: 모든 `.md` 파일은 반드시 **UTF-8**로 저장해야 하며, Windows 셸 출력/리다이렉션 과정에서 한글이 `?`로 깨지지 않았는지 확인합니다.

### 태그 (`tags`: 소문자 영문 케밥케이스 권장)
- 플랫폼: `dreamhack`, `ctf`, `wargame`
- 분야: `system-hacking`, `web-hacking`, `reversing`, `pwnable`
- 핵심 기법/키워드: 예) `chroot`, `shellcode`, `bof`, `xss`, `command-injection`, `aslr`

---

## 4. Write-Up 작성 원칙 (필수 준수)

1. **원문 기반 간결 작성 (늘어쓰기 금지)**
   - `tools/templates/writeup-template.md`의 섹션은 **원문 내용에 맞게 선택적으로 사용**합니다.
   - 짧은 문제를 억지로 길게 늘리지 않고, 원문에 있는 핵심만 명확히 정리합니다.
2. **Flag 호버 블러 처리 (텍스트 + 이미지 모두 지원)**
   - Flag는 공개하되, 스포일러 방지를 위해 **반드시 `.flag-spoiler` 클래스를 적용**해 마우스를 올렸을 때만 보이게 합니다.
   - 텍스트/인라인 코드: `` `DH{...}`{: .flag-spoiler } `` 또는 `<span class="flag-spoiler">DH{...}</span>`
   - 이미지: `![Flag](/assets/img/posts/<slug>/flag.png){: .flag-spoiler }`
   - 방문자가 깨진 이미지로 오해하지 않도록 제목에 `### Flag (마우스를 올리면 확인 가능)`처럼 짧은 안내를 함께 적습니다.
   - `validate_post.py`가 `.flag-spoiler` 없이 노출된 생(raw) Flag 문자열을 자동 차단합니다. (단, 이미지 내부의 Flag는 `.flag-spoiler` 적용 여부를 직접 확인하세요.)
3. **코드는 마크다운 코드 블록으로 작성**
   - `file`, `checksec`, 디컴파일 코드(`c`), 익스플로잇(`python`)은 가능하면 코드 블록으로 작성해 복사·검색이 가능하게 합니다.
   - 이미지는 실행 결과, 메모리 구조, Ghidra/IDA 그래프 등 시각 자료가 필요한 경우에만 선별합니다.
4. **이미지 최적화**
   - `.bmp` 등 대용량 이미지는 `.png`로 변환해 `assets/img/posts/<slug>/`에 저장합니다.
   - 동아리 표지 로고(`image1.JPG`) 등 장식용 이미지는 제외합니다.
5. **발표 자료 포스팅 방식**
   - 슬라이드 문장을 그대로 나열하지 않고, 독립적으로 읽히는 설명형 글로 구성합니다.
   - 주제를 바로 드러내는 제목과 짧은 도입을 두고, 개념에서 예시·적용 순으로 `##`/`###` 제목을 구성합니다.
   - 원문에 있는 흐름도·코드·비교표는 본문에 필요한 형태로 옮기고, 슬라이드에 없는 설명은 추측해 보충하지 않습니다.
   - 본문 마지막에 원본 PDF 미리보기를 둡니다. 별도 다운로드 링크는 추가하지 않습니다.

---

## 5. 업로드 워크플로우

1. **원본 변환**
   - `.hwpx`:
     ```powershell
     python tools/hwpx_to_post.py "<hwpx_path>" --slug "<slug>" --category "System Hacking" --tags "dreamhack,system-hacking"
     ```
   - `.pdf`: 텍스트/이미지를 추출해 `_drafts/YYYY-MM-DD-<slug>.md`와 `assets/img/posts/<slug>/`로 동일하게 정리합니다.
2. **초안 정리**: 원문에 맞춰 불필요한 표지/장식을 제거하고, Flag 텍스트·이미지에 `.flag-spoiler` 적용 확인.
3. **사전 검증**:
   ```powershell
   python tools/validate_post.py "_posts/YYYY-MM-DD-<slug>.md"
   ```
4. **커밋 및 푸시**: 검증 통과 후 `_posts/`로 이동해 **포스트 1건 = 커밋 1개** 원칙으로 커밋·푸시합니다 (`docs: add <slug> write-up`).
