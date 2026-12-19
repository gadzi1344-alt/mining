#!/usr/bin/env bash
# Linux/macOS: backend -> туннель -> URL в .env -> перезапуск бота
set -euo pipefail
cd "$(dirname "$0")"

if [ ! -f .env ]; then
  cp .env.example .env
  read -rp "Вставь токен бота от @BotFather: " TOKEN
  sed -i.bak "s|^BOT_TOKEN=.*|BOT_TOKEN=$TOKEN|" .env && rm -f .env.bak
  read -rp "Твой Telegram ID для админки (Enter - пропустить): " AID
  sed -i.bak "s|^ADMIN_IDS=.*|ADMIN_IDS=$AID|" .env && rm -f .env.bak
  SECRET=$(head -c 32 /dev/urandom | od -An -tx1 | tr -d ' \n')
  sed -i.bak "s|^JWT_SECRET=.*|JWT_SECRET=$SECRET|" .env && rm -f .env.bak
fi

docker compose up -d --build db backend tunnel

URL=""
for _ in $(seq 1 40); do
  URL=$(docker compose logs tunnel 2>&1 | grep -oE 'https://[a-z0-9-]+\.trycloudflare\.com' | grep -v '^https://api\.' | tail -n1 || true)
  [ -n "$URL" ] && break
  sleep 2
done
[ -n "$URL" ] || { echo "Не удалось получить URL туннеля: docker compose logs tunnel"; exit 1; }

sed -i.bak "s|^WEBAPP_URL=.*|WEBAPP_URL=$URL|" .env && rm -f .env.bak
docker compose up -d --force-recreate backend
echo "Готово. WebApp: $URL — открой бота и нажми /start"
