# Ksenia Nutrition — CMS на Django

Одностраничный лендинг нутрициолога с админкой для правки контента, формой заявки
(отправка на email) и выбором тарифа.

Стек: **Python 3 + Django 5 + SQLite** (база не требует отдельного сервера БД),
админка — встроенная Django + `django-nested-admin` для вложенных тарифов/пунктов.
Вёрстка перенесена из статической версии (`html-theme`) и соответствует БЭМ.

## Возможности

- Админка `/admin/` — весь контент редактируется на одной странице «Настройки сайта»:
  заголовки, текст «Обо мне», факты, методики (иконки + описание), тарифы
  (цена + пункты «входит/не входит»), галерея, соц-ссылки, фото.
- Форма заявки: имя, email, телефон + **выбор тарифа** (select).
- **Клик по тарифу** на странице автоматически подставляет тариф в форму и скроллит к ней.
- Заявки сохраняются в БД (раздел «Заявки» в админке) и **отправляются на email**,
  который задаётся в админке (поле «Email для заявок»).
- Редактируемые изображения хранятся в `media/`, дефолтные подставляются автоматически.

## Локальный запуск

```bash
cd ksenpa-cms
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_content      # залить контент по умолчанию
python manage.py createsuperuser   # пользователь для входа в /admin/
python manage.py runserver
```

Откройте `http://127.0.0.1:8000/`, админка — `http://127.0.0.1:8000/admin/`.

## Как редактировать контент

1. Войдите в `/admin/` под созданным пользователем.
2. Откройте **«Настройки сайта»** — там все поля и вложенные списки (факты, методики,
   тарифы с пунктами, галерея, соц-ссылки).
3. В поле **«Email для заявок»** укажите адрес, куда приходят заявки.
4. Заявки с формы видны в разделе **«Заявки»**.

## Настройка отправки почты

Форма использует стандартный SMTP Django. Задайте переменные окружения
(см. `.env.example`) или впишите значения в `config/settings.py`.
Адрес получателя задаётся в админке (поле «Email для заявок»), SMTP-доступы — через
переменные окружения. Для бесплатной отправки подойдёт SMTP вашего хостинга,
Яндекс 360 / почта для домена, или бесплатный тариф транзакционного сервиса
(Brevo/SendGrid и т.п.).

## Деплой на Ubuntu 26.04

Требуется: Python 3.12+, pip, Nginx.

```bash
# 1. Код
sudo mkdir -p /opt/ksenpa && sudo chown $USER /opt/ksenpa
cp -r ksenpa-cms /opt/ksenpa/
cd /opt/ksenpa/ksenpa-cms

# 2. Окружение
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 3. Переменные окружения (см. .env.example) — создайте /opt/ksenpa/ksenpa-cms/.env
#    и экспортируйте их в systemd через EnvironmentFile

# 4. База и контент
python manage.py migrate
python manage.py seed_content
python manage.py createsuperuser
python manage.py collectstatic --noinput

# 5. systemd-сервис (/etc/systemd/system/ksenpa.service)
```

Пример `ksenpa.service` (Gunicorn):

```ini
[Unit]
Description=Ksenia Nutrition
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/opt/ksenpa/ksenpa-cms
EnvironmentFile=/opt/ksenpa/ksenpa-cms/.env
ExecStart=/opt/ksenpa/ksenpa-cms/venv/bin/gunicorn config.wsgi:application \
    --bind 127.0.0.1:8000 --workers 3

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload && sudo systemctl enable --now ksenpa
```

Nginx (`/etc/nginx/sites-available/ksenpa`):

```nginx
server {
    listen 80;
    server_name example.com;

    client_max_body_size 20m;

    location /static/ {
        alias /opt/ksenpa/ksenpa-cms/staticfiles/;
    }
    location /media/ {
        alias /opt/ksenpa/ksenpa-cms/media/;
    }
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

```bash
sudo ln -s /etc/nginx/sites-available/ksenpa /etc/nginx/sites-enabled/
sudo nginx -t && sudo systemctl reload nginx
# HTTPS: sudo apt install certbot python3-certbot-nginx && sudo certbot --nginx
```

## Структура

```
ksenpa-cms/
├── manage.py
├── requirements.txt
├── .env.example
├── config/           # настройки и корневые URL
├── landing/          # приложение: модели, админка, view, шаблон
│   ├── models.py     # SiteSettings (singleton) + факты/методики/тарифы/галерея/соц/заявки
│   ├── admin.py      # админка (одна страница + вложенные тарифы)
│   ├── forms.py      # форма заявки (валидация, select тарифа)
│   ├── views.py      # рендер + сохранение заявки + отправка email
│   ├── management/commands/seed_content.py  # заливка контента по умолчанию
│   └── templates/landing/index.html
├── static/           # css / js / img (БЭМ-вёрстка)
└── media/            # загружаемые через админку изображения (создаётся seed)
```
