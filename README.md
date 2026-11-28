# Ksenia Nutrition — CMS на Django

Одностраничный лендинг нутрициолога с админкой для правки контента, формой заявки
(отправка на email) и выбором тарифа (select + клик по карточке).

Стек: **Python 3 + Django 5 + PostgreSQL**, админка — встроенная Django +
`django-nested-admin` для вложенных тарифов/пунктов. Деплой — **Docker Compose**
(Traefik с HTTPS + Django/Gunicorn + PostgreSQL в отдельных контейнерах).
Вёрстка перенесена из статической версии (`html-theme`) и соответствует БЭМ.

## Возможности

- Админка `/admin/` — весь контент редактируется на одной странице «Настройки сайта»:
  заголовки, текст «Обо мне», факты, методики (иконки + описание), тарифы
  (цена + пункты «входит/не входит»), галерея, соц-ссылки, фото.
- Форма заявки: имя, email, телефон + **выбор тарифа** (select).
- **Клик по тарифу** подставляет тариф в форму и скроллит к ней.
- Заявки сохраняются в БД (раздел «Заявки») и **отправляются на email**
  (адрес задаётся в админке, SMTP — через переменные окружения).

## Локальный запуск (SQLite)

```bash
cd ksenpa-cms
python3 -m venv venv && source venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py seed_content
python manage.py createsuperuser
python manage.py runserver
```

Без переменной `POSTGRES_DB` используется SQLite (удобно для разработки).

## Деплой (Docker Compose + Traefik + PostgreSQL)

Требуется сервер с Docker. Контейнеры: `traefik` (прокси + HTTPS), `web`
(Django + Gunicorn + WhiteNoise), `db` (PostgreSQL) — в одной сети `web`.

### 1. Переменные окружения

Скопируйте `.env.example` в `.env` и заполните (секреты и SMTP). Минимум:

```dotenv
DJANGO_SECRET_KEY=...
DJANGO_ALLOWED_HOSTS=ksenpa.ru,www.ksenpa.ru
DJANGO_CSRF_TRUSTED_ORIGINS=https://ksenpa.ru,https://www.ksenpa.ru
POSTGRES_DB=ksenpa
POSTGRES_USER=ksenpa
POSTGRES_PASSWORD=...
DJANGO_EMAIL_HOST=connect.smtp.bz
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_HOST_USER=admin@lextorium.com
DJANGO_EMAIL_HOST_PASSWORD=...
DJANGO_EMAIL_USE_TLS=True
DJANGO_DEFAULT_FROM_EMAIL=admin@lextorium.com
ACME_EMAIL=admin@lextorium.com
TRAEFIK_AUTH=admin:$(openssl passwd -apr1 'пароль')
```

### 2. Запуск

```bash
# на сервере, после git clone
sudo ./deploy.sh            # ставит Docker, создаёт swap и .env, поднимает контейнеры
```

Или вручную:

```bash
docker compose up -d --build
docker compose exec web python manage.py seed_content
docker compose exec web python manage.py createsuperuser
```

### 3. DNS

Добавьте A-записи на IP сервера:

- `ksenpa.ru` → IP сервера
- `www.ksenpa.ru` → IP сервера
- `traefik.ksenpa.ru` → IP сервера (дашборд Traefik)

После этого Traefik автоматически выпустит Let's Encrypt-сертификат для
`ksenpa.ru` и `www.ksenpa.ru`.

## Обновление после правок кода

```bash
git pull
docker compose up -d --build
docker compose exec web python manage.py migrate --noinput
```

## Структура

```
ksenpa-cms/
├── manage.py
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── entrypoint.sh
├── deploy.sh
├── .env.example
├── config/           # настройки и корневые URL
├── landing/          # приложение: модели, админка, view, шаблон
│   ├── models.py     # SiteSettings (singleton) + факты/методики/тарифы/галерея/соц/заявки
│   ├── admin.py      # админка (одна страница + вложенные тарифы)
│   ├── forms.py      # форма заявки (валидация, select тарифа)
│   ├── views.py      # рендер + сохранение заявки + отправка email
│   ├── management/commands/seed_content.py
│   └── templates/landing/index.html
├── static/           # css / js / img (БЭМ-вёрстка)
└── media/            # загружаемые изображения (volume, создаётся seed)
```
