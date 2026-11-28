#!/usr/bin/env bash
# Деплой Ksenia Nutrition через Docker Compose (Traefik + Django + PostgreSQL).
# Запуск НА СЕРВЕРЕ:  sudo ./deploy.sh
# Перед первым запуском создайте .env (см. .env.example) или скрипт создаст его сам
# с СГЕНЕРИРОВАННЫМИ секретами (тогда SMTP придётся дописать в .env вручную).
set -euo pipefail

cd "$(dirname "$0")"

if [ "$(id -u)" -ne 0 ]; then
  echo "Запустите от root: sudo ./deploy.sh"
  exit 1
fi

# 1. Docker Engine + Compose plugin
if ! command -v docker >/dev/null 2>&1; then
  echo "== Установка Docker =="
  export DEBIAN_FRONTEND=noninteractive
  apt-get update -y
  apt-get install -y ca-certificates curl
  install -m 0755 -d /etc/apt/keyrings
  curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
  chmod a+r /etc/apt/keyrings/docker.asc
  . /etc/os-release
  echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${VERSION_CODENAME} stable" \
    > /etc/apt/sources.list.d/docker.list
  apt-get update -y
  apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
fi

# 2. Swap (небольшой, на случай нехватки памяти при сборке)
if ! swapon --show | grep -q .; then
  echo "== Создание swap 2G =="
  fallocate -l 2G /swapfile || dd if=/dev/zero of=/swapfile bs=1M count=2048
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  grep -q '/swapfile' /etc/fstab || echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

# 3. .env (если нет — генерируем секреты)
if [ ! -f .env ]; then
  echo "== Создание .env =="
  SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
  PGPASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(32))')"
  TRAEFIK_PASS="$(python3 -c 'import secrets; print(secrets.token_urlsafe(12))')"
  AUTH_HASH="$(openssl passwd -apr1 "$TRAEFIK_PASS")"
  cat > .env <<EOF
DJANGO_SECRET_KEY=${SECRET_KEY}
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=ksenpa.ru,www.ksenpa.ru
DJANGO_CSRF_TRUSTED_ORIGINS=https://ksenpa.ru,https://www.ksenpa.ru
DJANGO_COOKIE_SECURE=True
POSTGRES_DB=ksenpa
POSTGRES_USER=ksenpa
POSTGRES_PASSWORD=${PGPASS}
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DJANGO_EMAIL_HOST=connect.smtp.bz
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_HOST_USER=admin@lextorium.com
DJANGO_EMAIL_HOST_PASSWORD=CHANGE_ME_SMTP
DJANGO_EMAIL_USE_TLS=True
DJANGO_EMAIL_USE_SSL=False
DJANGO_DEFAULT_FROM_EMAIL=admin@lextorium.com
ACME_EMAIL=admin@lextorium.com
TRAEFIK_AUTH=admin:${AUTH_HASH}
EOF
  chmod 600 .env
  echo "Дашборд Traefik (traefik.ksenpa.ru): логин admin, пароль ${TRAEFIK_PASS}" | tee deploy_credentials.txt
  echo "!!! Допишите в .env DJANGO_EMAIL_HOST_PASSWORD (SMTP) !!!"
fi

# 4. Сборка и запуск
echo "== docker compose up =="
docker compose up -d --build

echo ""
echo "Готово. Первый запуск (один раз):"
echo "  docker compose exec web python manage.py seed_content"
echo "  docker compose exec web python manage.py createsuperuser"
