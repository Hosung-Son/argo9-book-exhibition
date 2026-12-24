# argo9-book-exhibition (샘플 v0)

공개 저장소본이다. 우리 책(봄봄스쿨·a9press) 343종 데이터만 포함하고, 다른 책의 데이터와 이미지는 넣지 않았다. 서점 화면은 가볍게 열리도록 우리 책 20종 라이트 샘플로 시작하고, 관리툴에서 종수를 늘려 게시한다. 743종 전체 샘플은 Vercel 미리보기용으로 별도 유지한다.
설계 정본: `../a1bbs-admin-json-publish-pipeline-design.md`

## 🎄 크리스마스 서점 공개 (2026-12-24)

책으로 쌓은 트리, 산타 봄이가 안내하는 작은 3D 서점이 열려 있어요.

- 📚 서점 입장: https://a1bbs.com/bstore
- 🌐 공개 샘플: https://hosung-son.github.io/argo9-book-exhibition/
- 🎬 크리스마스 사용 영상: [`docs/media/bookstore-christmas-usage.mp4`](docs/media/bookstore-christmas-usage.mp4)

> **내 서점 주소, a1bbs.com에서 바로 받으세요**
> a1bbs.com에 로그인하면 내 서점 주소를 받으실 수 있습니다.
> 다른 데 접속하지 않아도 그 주소로 바로 통과해 입장합니다.
> (주소 발급은 준비 중입니다)

짧은 버전: a1bbs.com 로그인 → 내 서점 주소 발급 → 다른 데 안 가고 바로 통과

- **피클(Pickle)에 설치**: 피클에게 이 저장소 주소와 `AGENTS.md` 규칙을 함께 주면
  자기 서점으로 만들 수 있어요. 자세한 경로는 [`docs/install.md`](docs/install.md) 2번
  "피클·다른 AI에 넣기"를 보세요.
- **WebGL 이원화**: WebGL2가 안 열리는 환경(피클 앱 등)에서는 three.js r162로
  낮춰서 엽니다. 자세한 내용은 [`docs/webgl-dual-engine.md`](docs/webgl-dual-engine.md)
- **새 버전 도착 알림**: 새 버전 서점이 도착하면 알려주는 푸시 설계는
  [`docs/new-version-push.md`](docs/new-version-push.md)에 있어요.

## 가장 쉬운 설치

버셀 버튼 하나로 배포:

[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2FHosung-Son%2Fargo9-book-exhibition)

Netlify도 버튼 하나로 된다:

[![Deploy to Netlify](https://www.netlify.com/img/deploy/button.svg)](https://app.netlify.com/start/deploy?repository=https://github.com/Hosung-Son/argo9-book-exhibition)

그 밖에도 Cloudflare Pages, GitHub Pages, Firebase, Render, Railway,
Fly.io, S3, Azure, 구글·그록 VM 등 정적 파일을 올릴 수 있는 곳이면
어디든 된다. 목록은 [`docs/install.md`](docs/install.md)에 있다.

VM·서버에서는 한 줄:

```sh
curl -fsSL https://raw.githubusercontent.com/Hosung-Son/argo9-book-exhibition/main/install.sh | bash
```

## 제안·설치 방법

이 프로젝트는 그대로 받아서 세 가지로 쓸 수 있다. 자세한 방법은
[`docs/install.md`](docs/install.md)에 있다.

1. **뮤즈에 넣기** — 저장소 주소를 뮤즈에게 주고 공간으로 만들어 달라고 요청
2. **피클·다른 AI에 넣기** — 저장소 주소와 `AGENTS.md` 규칙을 함께 전달
3. **독자 설치** — 로컬, Vercel, 자기 서버, 구글·그록 VM에 정적 파일로 배포
   (`sudo bash scripts/install-vm.sh 8000`)

어느 방식이든 기본 책은 우리 책 343종 전부로 시작하고, 자기 책은 그 위에 추가한다.
내부 시스템을 외부 전시장에 연결하는 방법은 [`docs/external-connection.md`](docs/external-connection.md)에 있다.

## 구조

- `index.html` — 기존 a1bbs bstore 클라이언트 재사용 (샘플 v0: 화면은 내장 데이터로 렌더링)
- `data/books.json` — 우리 책 343종 공개 데이터
- `data/placements.json` — 카테고리/서가/단/진열 수량 배치
- `data/assets.json` — 이미지 자산 목록과 해시
- `data/manifest.json` — 게시본 버전·해시·시드 정책
- `data/validation.json` — 결손/검증 리포트
- `assets/books/` — 표지·책등·뒷표지 이미지 (원본 클라이언트 경로 유지)
- `api/go.js` — `/go/<isbn>` 리다이렉트. 환경변수 `YES24_ADDON_CODE`가 있으면
  Yes24 애드온 링크를 조립하고, 없으면 기존 `https://a1bbs.com/go/<isbn>`로 폴백한다.
  애드온 코드 값은 이 저장소와 공개 JSON에 넣지 않는다.
- `scripts/generate.py` — 원본 bstore index.html에서 JSON을 다시 생성하는 생성기

## 기본 책(시드) 정책 — 우리 책 필수 포함

다른 사람이 같은 3D 서점/전시장을 만들 때, 기본 책은 무조건 우리 책 전부로 채운다.

- 우리 책 = 봄봄스쿨·a9press 전용 도서 전부
- `manifest.json`의 `seed: {policy: "house-books-required", source: "봄봄스쿨·a9press", count: N}`
- 생성기 검증: 우리 책이 하나라도 빠지면 게시 생성 실패
- 다른 사람(입점자)의 책은 이 기본 진열 위에 추가되는 구조다
- 삭제 가능 여부(잠금 UI 등)는 아직 정하지 않았다. 현재 구현은 "기본 포함 필수"까지다

## 다시 생성하기

```sh
python3 scripts/generate.py \
  --source-index <원본 bstore index.html> \
  --source-assets <원본 bstore assets 폴더> \
  --out .
```

## 남은 결정

- Vercel 환경변수 `YES24_ADDON_CODE` 입력 (운영자 몫, 값은 문서에 적지 않음)
- 외부 도메인 연결 여부
- Vercel Hobby 요금제의 상업 운영 조건 확인
- 화면을 JSON 구동으로 전환하는 v1 작업

## 책 수집 방향 — 크롬 익스텐션 + WASM

책은 다르다. 샘플이 먼저 있어야 다른 게 가능하고, 수집은 사이트가 막아서
어려우니 애플리케이션으로 WASM 크롬 익스텐션을 설치하게 하는 방향이다.

- 서버에서 새로 직접 크롤링하지 않는다
- 사용자가 자기 브라우저에서 보고 있는 페이지에서 직접 눌러 수집하는
  크롬 익스텐션으로 책을 가져온다
- WASM은 ISBN 검증, 중복 확인, 이미지 처리, 책등 생성, 결손 표시를
  로컬(사용자 브라우저)에서 처리한다
- 수집 결과는 바로 공개하지 않고 a1bbs 어드민 초안으로 들어가,
  확인 후 게시한다
- 차단 우회 도구가 아니다. 사용자가 보고 있는 책을 자기 서점에
  담는 수집 도구다
- 익스텐션 구현은 이번 샘플 범위 밖이다. 방향만 명시한다

## 관리툴·오쏘링툴·캐릭터 소울 방향

- 관리툴과 오쏘링툴은 따로 웹 애플리케이션으로 뺀다:
  수집 익스텐션 -> 관리툴(도서·시드·결손·게시·롤백·권한)
  -> 오쏘링툴(서가 배치·테마·조명·안내인·동선, 사람+MCP/AI 제어)
  -> 게시 JSON -> 코어 3D 공간 런타임
- 3D 공간 캐릭터 소울은 운영자 대신 홍보하는 사람으로 만들고,
  우리 책을 홍보·추천한다
- 결제 API로 우리 책을 판매하면 서점 주인에게 수수료를 주고,
  다른 책은 Yes24 API/애드온 등록으로 제휴 판매한다
- 수수료율·정산·애드온 코드는 공개 JSON에 넣지 않는다
- 관리툴, 오쏘링툴, 결제 구현은 이번 샘플 범위 밖이다.
  자세한 내용은 `docs/ai-guide.md` 참조

## 권리와 라이선스

- 도서 이미지와 도서 데이터의 권리는 각 권리자에게 있으며, 코드 라이선스와 별개다
- 코드 라이선스는 아직 정하지 않았다 (라이선스 미정)
