#!/usr/bin/env bash
# argo9-book-exhibition 한 줄 설치
# 사용법: curl -fsSL https://raw.githubusercontent.com/Hosung-Son/argo9-book-exhibition/main/install.sh | bash
# 포트 지정: PORT=9000 curl -fsSL .../install.sh | bash
set -euo pipefail

PORT="${PORT:-8000}"
DIR="${DIR:-argo9-book-exhibition}"
REPO="https://github.com/Hosung-Son/argo9-book-exhibition.git"

if [ -d "$DIR/.git" ]; then
  echo "기존 설치를 업데이트합니다: $DIR"
  git -C "$DIR" pull --ff-only
else
  git clone "$REPO" "$DIR"
fi

cd "$DIR"
if [ "$(id -u)" -eq 0 ]; then
  bash scripts/install-vm.sh "$PORT"
else
  echo "서비스 등록까지 하려면 sudo로 다시 실행하세요:"
  echo "  cd $DIR && sudo bash scripts/install-vm.sh $PORT"
  echo "바로 보려면:"
  echo "  cd $DIR && python3 -m http.server $PORT"
fi
