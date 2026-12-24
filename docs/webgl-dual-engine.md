# WebGL 이원화 (three.js r186 / r162)

서점은 기기에서 열리는 WebGL에 따라 엔진을 골라 씁니다.

| 환경 | 엔진 | 파일 |
|---|---|---|
| WebGL2 가능 (대부분의 브라우저) | three.js r186 | `assets/three.min.js` |
| WebGL1만 가능 (피클 앱 등 일부 WebView) | three.js r162 | `assets/three-r162.min.js` |
| 둘 다 불가 | 안내 문구 표시 후 중단 | — |

- r163부터 three.js는 WebGL1을 제거해서, WebGL2가 안 열리는 환경에서는
  로딩 30% 직후 `WebGLRenderer` 생성이 실패했습니다. 그래서 이원화했습니다.
- 로더는 시작할 때 임시 캔버스로 `webgl2` / `webgl` 가능 여부를 확인하고
  맞는 파일을 불러옵니다. r186 로딩이 실패하면 r162로 한 번 더 시도합니다.
- 테스트용 강제 지정: 주소 뒤에 `?engine=162` 또는 `?engine=186`.
- 피클 미니앱처럼 파일을 인라인해야 하는 환경은, 로더 스크립트 앞에
  `three-r162.min.js`를 인라인하면 됩니다. 이미 `window.THREE`가 있으면
  로더는 그 엔진을 그대로 씁니다.
- r162 파일은 three@0.162.0 모듈을 전역 `THREE` 번들로 만든 것입니다.
  서점 코드가 쓰는 API는 r162에 전부 있는 것을 확인했습니다.
