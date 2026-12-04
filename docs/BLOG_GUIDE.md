# Blog Operations & Write-Up Guide (`taeyj123.github.io`)

이 문서는 `taeyj123.github.io` 블로그를 운영하는 AI 에이전트(Antigravity/Gemini, Codex/GPT)와 작성자가 일관된 품질로 글을 발행·관리하기 위한 표준 가이드입니다.

---

## 1. 블로그 시스템 구조

- **테마**: `jekyll-theme-chirpy` (`_config.yml` 기반)
- **배포**: `main` 브랜치 push → `.github/workflows/pages-deploy.yml` 실행 (`jekyll b` + `htmlproofer` 링크 검사 + GitHub Pages 배포)
- **URL 규칙**:
  - 포스트: `/posts/:title/`
  - 이미지: `/assets/img/posts/<slug>/`
- **제외 경로 (`exclude`)**: `docs/`, `tools/`는 빌드 결과(`_site`)에 포함되지 않음.

---

## 2. 카테고리 및 태그 표준

### 카테고리 (`categories`: 최대 2단계)
- **CTF / Wargame Write-Up**:
  - `[CTF/Wargame, System Hacking]`
  - `[CTF/Wargame, Web Hacking]`
  - `[CTF/Wargame, Reversing]`
  - `[CTF/Wargame, Crypto]`
- **기타 분야** (기존 포스트와 일치):
  - `[개발]`
  - `[버그바운티]`
  - `[공모전/자격증]`
  - `[논문/학회]`
  - `[블로그/기술문서]`

### 태그 (`tags`: 소문자 영문 케밥케이스 권장)
- 플랫폼: `dreamhack`, `ctf`, `wargame`
- 분야: `system-hacking`, `web-hacking`, `reversing`, `pwnable`
- 핵심 기법/키워드: 예) `chroot`, `shellcode`, `bof`, `xss`, `command-injection`, `aslr`

---

## 3. Write-Up 작성 원칙 (필수 준수)

1. **Flag 절대 노출 금지**
   - Dreamhack(`DH{...}`), CTF(`FLAG{...}`, `CTF{...}`) 등 실제 플래그 문자열이 본문이나 이미지에 그대로 노출되면 안 됩니다.
   - 본문에는 `DH{REDACTED}` 또는 `DH{...}`로 마스킹하고, 플래그가 찍힌 스크린샷은 **크롭/블러 처리하거나 제외**합니다.
2. **코드는 반드시 마크다운 코드 블록으로 작성**
   - `file`, `checksec`, 디컴파일 코드(`c`), 익스플로잇(`python`)은 스크린샷으로만 때우지 않고 코드 블록으로 작성해 검색·복사가 가능하게 합니다.
   - 이미지는 **실행 결과, 메모리 레이아웃, Ghidra/IDA 그래프 등 시각 자료가 꼭 필요한 경우에만** 선별해 넣습니다.
3. **이미지 최적화**
   - `.bmp` 등 대용량 이미지는 반드시 `.png` 또는 `.webp`로 변환해 `assets/img/posts/<slug>/`에 저장합니다.
   - 동아리 표지 로고 등 문서 장식용 이미지는 포스트 본문에 넣지 않습니다.
4. **Chirpy Callout 활용**
   - 핵심 개념: `{: .prompt-info }`
   - 팁/요약: `{: .prompt-tip }`
   - 주의사항: `{: .prompt-warning }`

---

## 4. Write-Up 업로드 워크플로우

1. **원본 변환 (`.hwpx` → 초안)**
   ```powershell
   python tools/hwpx_to_post.py "<hwpx_path>" --slug "<slug>" --category "System Hacking" --tags "dreamhack,system-hacking"
   ```
   - `_drafts/YYYY-MM-DD-<slug>.md`와 `assets/img/posts/<slug>/*.png`가 생성됩니다.
2. **본문 다듬기**
   - `tools/templates/writeup-template.md` 구조에 맞춰 분석/익스플로잇 코드 블록을 보강하고, 불필요한 표지/장식 요소 및 플래그 노출 이미지를 제거합니다.
3. **사전 검증**
   ```powershell
   python tools/validate_post.py "_posts/YYYY-MM-DD-<slug>.md"
   ```
   - Front Matter, 이미지 존재 여부, Flag 유출 패턴, 대용량/BMP 이미지를 자동 검사합니다.
4. **배포 및 커밋**
   - 검증 통과 후 `_posts/`로 이동하고 단일 기능 단위로 커밋·푸시합니다 (`docs: add <slug> write-up`).
   - 언제든 `git revert <hash>`로 되돌릴 수 있게 포스트 1건당 1커밋 원칙을 유지합니다.
