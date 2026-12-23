# 설치·제안 방법

이 프로젝트는 세 가지 방식으로 제안하고 설치할 수 있다.

1. 뮤즈에 넣기
2. 피클이나 다른 AI에 넣기
3. 독자 설치 (자기 서버·Vercel·로컬)

어느 방식이든 기본 책은 우리 책(봄봄스쿨·a9press) 343종 전부로 시작한다.
자기 책은 그 위에 추가한다.

## 1. 뮤즈에 넣기

뮤즈에게 저장소 주소를 주고 이렇게 요청한다.

```text
이 프로젝트를 받아서 내 뮤즈 공간에 3D 서점으로 만들어줘.
https://github.com/Hosung-Son/argo9-book-exhibition

먼저 AGENTS.md와 docs/ai-guide.md를 읽고,
기본 책(봄봄스쿨·a9press 343종)은 빼지 말고,
내 책은 그 위에 추가하는 구조로 만들어줘.
```

뮤즈가 할 일:

- 저장소를 받아 `index.html`, `data/*.json`, `assets/books/`를 공간에 올린다
- 서가 배치, 테마, 조명, 안내인 캐릭터를 취향에 맞게 바꾼다
- 책 클릭은 `/go/<isbn>` 또는 기존 `https://a1bbs.com/go/<isbn>`로 연결한다
- 실제 렌더 화면으로 책등·표지가 보이는지 확인한다

## 2. 피클·다른 AI에 넣기

피클이나 다른 AI 에이전트에도 같은 방식으로 제안할 수 있다.
저장소 주소와 함께 아래 지시를 그대로 준다.

```text
이 GitHub 프로젝트를 받아서 3D 서점 웹앱으로 설치해줘.
https://github.com/Hosung-Son/argo9-book-exhibition

규칙:
- AGENTS.md와 docs/ai-guide.md를 먼저 읽어라
- 기본 책은 봄봄스쿨·a9press 343종 전부, 빼지 마라
- Yes24 애드온 코드, 공급가, 수수료율을 코드와 JSON에 넣지 마라
- 결손 데이터는 지어내지 말고 gaps로 표시하라
- 설치 후 실제 화면에서 서가와 책등이 보이는지 확인하라
```

AI가 파일을 직접 받을 수 없는 환경이면 저장소를 ZIP으로 내려받아
프로젝트 폴더째 첨부한다. `index.html` 하나만으로는 이미지가 빠지므로
`assets/`와 `data/`를 함께 넣어야 한다.

## 3. 독자 설치

### 로컬에서 바로 보기

```sh
git clone https://github.com/Hosung-Son/argo9-book-exhibition.git
cd argo9-book-exhibition
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000`을 연다.
파일을 직접 여는 방식(`file://`)은 이미지와 JSON 경로 때문에 권장하지 않는다.

### Vercel에 배포

```sh
npm i -g vercel
vercel
```

또는 Vercel 대시보드에서 이 저장소를 Import한다.
`vercel.json`과 `api/go.js`가 포함돼 있어 `/go/<isbn>` 리다이렉트가 함께 배포된다.

Yes24 애드온을 자기 것으로 쓰려면 Vercel 환경변수에
`YES24_ADDON_CODE`를 등록한다. 값은 코드와 JSON에 적지 않는다.
환경변수가 없으면 기존 `https://a1bbs.com/go/<isbn>`로 넘어간다.

### 자기 서버에 설치

정적 파일만으로 동작하므로 nginx, Apache, Caddy 등 아무 웹서버에나 올릴 수 있다.

```sh
git clone https://github.com/Hosung-Son/argo9-book-exhibition.git
cp -r argo9-book-exhibition/* /var/www/bookstore/
```

`/go/<isbn>` 서버리스 함수는 Vercel 전용이다.
자기 서버에서는 기존 `https://a1bbs.com/go/<isbn>` 링크를 쓰거나,
같은 규칙으로 리다이렉트 핸들러를 직접 구현한다.

### 구글·그록 VM에 설치

Google Cloud VM이나 Grok VM 같은 리눅스 VM에도 그대로 설치된다.
정적 파일이라 무거운 런타임이 필요 없다.

```sh
git clone https://github.com/Hosung-Son/argo9-book-exhibition.git
cd argo9-book-exhibition
sudo bash scripts/install-vm.sh 8000
```

설치 스크립트가 하는 일:

- systemd 서비스 `argo9-book-exhibition`으로 등록해 재부팅 후에도 자동으로 뜬다
- 포트 8000에서 서점을 서빙한다 (인자로 포트 변경 가능)

설치 후 확인:

```sh
curl -I http://localhost:8000/
sudo systemctl status argo9-book-exhibition
```

외부에서 접속이 안 되면 VM 방화벽에서 해당 포트를 열어야 한다.
Google Cloud VM은 VPC 방화벽 규칙에서, 그 밖의 VM은 각 콘솔의
보안 그룹·방화벽 설정에서 연다. 도메인과 HTTPS를 붙이려면
앞단에 nginx나 Caddy를 두고 이 포트로 프록시한다.

## 배포처는 많다

정적 파일이라 Vercel 말고도 어디든 올릴 수 있다.
저장소를 연결하거나 폴더를 올리면 끝나는 곳들이다.

| 배포처 | 방법 |
|---|---|
| Vercel | README의 Deploy 버튼, 또는 저장소 Import |
| Netlify | [Deploy to Netlify](https://app.netlify.com/start/deploy?repository=https://github.com/Hosung-Son/argo9-book-exhibition) |
| Cloudflare Pages | 대시보드에서 저장소 연결, 빌드 명령 없음, 출력 폴더 `/` |
| GitHub Pages | 저장소 Settings > Pages에서 main 브랜치 선택 |
| Firebase Hosting | `firebase init hosting` 후 public 폴더를 `.`로 지정 |
| Render / Railway / Fly.io | 정적 사이트 또는 가벼운 웹 서비스로 저장소 연결 |
| AWS S3 + CloudFront | 버킷에 파일 업로드, 정적 웹 호스팅 |
| Azure Static Web Apps | 저장소 연결, 앱 위치 `/` |
| Google Cloud VM / Grok VM | `sudo bash scripts/install-vm.sh 8000` |
| 자기 서버 (nginx·Apache·Caddy) | 폴더를 웹 루트에 복사 |
| 뮤즈 / 피클 / 다른 AI | 저장소 주소를 주고 공간·앱으로 만들어 달라고 요청 |

`/go/<isbn>` 서버리스 함수는 Vercel 기준이다. 다른 배포처에서는
기존 `https://a1bbs.com/go/<isbn>` 링크를 쓰거나, 같은 규칙의
리다이렉트를 그 플랫폼 방식으로 구현한다. 서점 화면 자체는
어디서든 그대로 뜬다.

## 내 책 추가하기

1. 관리툴 또는 어드민에서 도서를 추가한다 (수집은 WASM 크롬 익스텐션 방향)
2. `scripts/generate.py`로 JSON을 다시 생성한다
3. 우리 책 시드가 빠지면 생성 검증이 실패한다. 우회하지 말고 원인을 고친다
4. 미리보기에서 실제 화면을 확인한 뒤 게시한다

## 제안 문구 예시

> 3D 서점을 통째로 드립니다. 기본 책 343종이 깔려 있고,
> 뮤즈나 피클 같은 AI에 넣어 자기 서점으로 꾸밀 수도 있고,
> 자기 서버나 Vercel에 독자 설치할 수도 있습니다.
> 우리 책이 팔리면 수수료가 돌아가고, 다른 책은 Yes24 API로 붙입니다.
