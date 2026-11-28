#!/usr/bin/env bash
# Деплой Ksenia Nutrition на Ubuntu (LTS).
# Запуск НА СЕРВЕРЕ:  sudo ./deploy.sh <домен> [email-для-заявок]
# Пример:            sudo ./deploy.sh ksenia.example.com owner@example.com
set -euo pipefail

DOMAIN="${1:?Укажите домен, например: ksenia.example.com}"
FORM_EMAIL="${2:-}"

APP_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_USER="${APP_USER:-www-data}"

echo "== 1/7. Системные пакеты =="
export DEBIAN_FRONTEND=noninteractive
apt-get update -y
apt-get install -y python3 python3-venv python3-pip nginx

echo "== 2/7. Виртуальное окружение и зависимости =="
python3 -m venv "${APP_DIR}/venv"
"${APP_DIR}/venv/bin/pip" install --upgrade pip
"${APP_DIR}/venv/bin/pip" install -r "${APP_DIR}/requirements.txt"

echo "== 3/7. Файл окружения .env =="
if [ ! -f "${APP_DIR}/.env" ]; then
  SECRET_KEY="$(python3 -c 'import secrets; print(secrets.token_urlsafe(50))')"
  cat > "${APP_DIR}/.env" <<EOF
DJANGO_SECRET_KEY=${SECRET_KEY}
DJANGO_DEBUG=False
DJANGO_ALLOWED_HOSTS=${DOMAIN},www.${DOMAIN}
DJANGO_EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
DJANGO_DEFAULT_FROM_EMAIL=noreply@${DOMAIN}
EOF
  echo "Создан .env. SMTP по умолчанию — консоль (письма пишутся в лог)."
  echo "Позже впишите в .env реальные DJANGO_EMAIL_* для отправки писем."
else
  echo ".env уже существует — пропускаю."
fi

echo "== 4/7. База, контент и статика =="
"${APP_DIR}/venv/bin/python" "${APP_DIR}/manage.py" migrate
"${APP_DIR}/venv/bin/python" "${APP_DIR}/manage.py" seed_content
"${APP_DIR}/venv/bin/python" "${APP_DIR}/manage.py" collectstatic --noinput

echo "== 5/7. Права доступа =="
chown -R "${APP_USER}":"${APP_USER}" "${APP_DIR}"

echo "== 6/7. systemd-сервис (Gunicorn) =="
cat > /etc/systemd/system/ksenpa.service <<EOF
[Unit]
Description=Ksenia Nutrition
After=network.target

[Service]
User=${APP_USER}
Group=${APP_USER}
WorkingDirectory=${APP_DIR}
EnvironmentFile=${APP_DIR}/.env
ExecStart=${APP_DIR}/venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3

[Install]
WantedBy=multi-user.target
EOF

echo "== 7/7. nginx =="
cat > /etc/nginx/sites-available/ksenpa <<EOF
server {
    listen 80;
    server_name ${DOMAIN} www.${DOMAIN};
    client_max_body_size 20m;

    location /static/ { alias ${APP_DIR}/staticfiles/; }
    location /media/  { alias ${APP_DIR}/media/; }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF

ln -sf /etc/nginx/sites-available/ksenpa /etc/nginx/sites-enabled/ksenpa
rm -f /etc/nginx/sites-enabled/default

systemctl daemon-reload
systemctl enable --now ksenpa
nginx -t
systemctl reload nginx

echo ""
echo "Готово. Осталось:"
echo "  1) Создать администратора:"
echo "     sudo -u ${APP_USER} ${APP_DIR}/venv/bin/python ${APP_DIR}/manage.py createsuperuser"
if [ -n "${FORM_EMAIL}" ]; then
  echo "  2) В админке (Настройки сайта) указать Email для заявок: ${FORM_EMAIL}"
fi
echo "  3) HTTPS (рекомендуется):"
echo "     apt-get install -y certbot python3-certbot-nginx"
echo "     certbot --nginx -d ${DOMAIN} -d www.${DOMAIN}"
