#!/usr/bin/env bash
# argo9-book-exhibition VM 설치 스크립트
# Google Cloud VM, Grok VM 등 리눅스 VM에서 실행한다.
# 사용법: bash scripts/install-vm.sh [포트]   (기본 8000)
set -euo pipefail

PORT="${1:-8000}"
APP_DIR="$(cd "$(dirname "$0")/.." && pwd)"
SERVICE="argo9-book-exhibition"

echo "설치 위치: $APP_DIR"
echo "포트: $PORT"

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3가 필요합니다. 먼저 설치하세요: sudo apt-get install -y python3" >&2
  exit 1
fi

# systemd가 있으면 서비스로 등록해 재부팅 후에도 자동으로 뜬다.
if command -v systemctl >/dev/null 2>&1 && [ "$(id -u)" -eq 0 ]; then
  cat > "/etc/systemd/system/${SERVICE}.service" <<EOF
[Unit]
Description=argo9 3D book exhibition
After=network.target

[Service]
Type=simple
WorkingDirectory=${APP_DIR}
ExecStart=/usr/bin/python3 -m http.server ${PORT} --bind 0.0.0.0
Restart=on-failure
RestartSec=3

[Install]
WantedBy=multi-user.target
EOF
  systemctl daemon-reload
  systemctl enable --now "${SERVICE}.service"
  systemctl --no-pager --lines=5 status "${SERVICE}.service" || true
  echo "서비스 등록 완료: ${SERVICE} (포트 ${PORT})"
else
  echo "systemd 등록을 건너뜁니다. 직접 실행:"
  echo "  cd ${APP_DIR} && python3 -m http.server ${PORT} --bind 0.0.0.0"
  echo "루트 권한으로 다시 실행하면 서비스로 등록됩니다: sudo bash scripts/install-vm.sh ${PORT}"
fi

echo "확인: curl -I http://localhost:${PORT}/"
echo "외부 접속이 안 되면 VM 방화벽에서 ${PORT} 포트를 여세요."
