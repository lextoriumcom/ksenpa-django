from django.db import models

# Описание переменных для шаблонов писем (дублируется в help_text полей).
EMAIL_VARS_HELP = (
    'Доступные переменные: {{ name }} — имя, {{ email }} — email, '
    '{{ phone }} — телефон, {{ tariff }} — название тарифа, '
    '{{ tariff_price }} — цена тарифа, {{ tariff_period }} — период/формат тарифа, '
    '{{ created_at }} — дата и время заявки.'
)


class SingletonModel(models.Model):
    """Синглтон: в БД всегда одна запись (pk=1)."""

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


# ---------- Первый экран ----------
class HeroSettings(SingletonModel):
    title = models.CharField('Заголовок', max_length=200, default='Ксения Постоюк')
    image = models.ImageField('Фото', upload_to='hero/', blank=True, null=True)

    class Meta:
        verbose_name = 'Первый экран'
        verbose_name_plural = 'Первый экран'

    def __str__(self):
        return 'Первый экран'


class HeroFact(models.Model):
    settings = models.ForeignKey(HeroSettings, on_delete=models.CASCADE, related_name='facts')
    text = models.CharField('Текст', max_length=255)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Факт'
        verbose_name_plural = 'Факты'

    def __str__(self):
        return self.text


# ---------- Обо мне ----------
class AboutSettings(SingletonModel):
    text = models.TextField(
        'Текст',
        blank=True,
        default='Я не лечу, я <strong>восстанавливаю</strong> здоровье.',
        help_text='Можно использовать HTML: <strong> и <br /> для переноса строк.',
    )
    name = models.CharField('Имя', max_length=200, default='Ксения Постоюк')
    image = models.ImageField('Фото', upload_to='about/', blank=True, null=True)
    telegram_qr = models.ImageField('QR-код Telegram', upload_to='about/', blank=True, null=True)
    telegram_title = models.CharField('Заголовок Telegram', max_length=255, default='Смотрите мои гайды в telegram-канале')
    telegram_button_text = models.CharField('Текст кнопки Telegram', max_length=100, default='Перейти')
    telegram_url = models.URLField('Ссылка Telegram', blank=True, default='#')

    class Meta:
        verbose_name = 'Обо мне'
        verbose_name_plural = 'Обо мне'

    def __str__(self):
        return 'Обо мне'


# ---------- Методики ----------
class MethodsSettings(SingletonModel):
    title = models.CharField('Заголовок', max_length=255, default='Какие методики я использую')
    footer_text = models.CharField(
        'Финальный текст',
        max_length=300,
        default='По результатам диагностики составляется индивидуальная программа оздоровления!',
    )

    class Meta:
        verbose_name = 'Методики'
        verbose_name_plural = 'Методики'

    def __str__(self):
        return 'Методики'


class Method(models.Model):
    settings = models.ForeignKey(MethodsSettings, on_delete=models.CASCADE, related_name='methods')
    icon = models.ImageField('Иконка', upload_to='methods/', blank=True, null=True)
    title = models.CharField('Заголовок', max_length=255, help_text='Можно использовать <br /> для переноса строк.')
    description = models.TextField('Описание', blank=True, help_text='Можно использовать HTML: <br />.')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Методика'
        verbose_name_plural = 'Методики'

    def __str__(self):
        return self.title


# ---------- Тарифы ----------
class PricingSettings(SingletonModel):
    title = models.CharField('Заголовок', max_length=200, default='Тарифы')
    subtitle = models.CharField(
        'Подзаголовок',
        max_length=300,
        default='Выберите подходящий вариант для достижения ваших целей в здоровье',
    )
    disclaimer = models.TextField(
        'Примечание под тарифами',
        blank=True,
        default='<strong>Важно:</strong> Все консультации включают работу с методиками диагностики.',
        help_text='Можно использовать HTML.',
    )

    class Meta:
        verbose_name = 'Тарифы'
        verbose_name_plural = 'Тарифы'

    def __str__(self):
        return 'Тарифы'


class Tariff(models.Model):
    settings = models.ForeignKey(PricingSettings, on_delete=models.CASCADE, related_name='tariffs')
    name = models.CharField('Название', max_length=255)
    price = models.CharField('Цена', max_length=50)
    period = models.CharField('Период / формат', max_length=100, blank=True)
    is_featured = models.BooleanField('Выделить тариф', default=False)
    badge = models.CharField('Текст метки', max_length=100, blank=True)
    button_text = models.CharField('Текст кнопки', max_length=100, default='Выбрать тариф')
    button_url = models.CharField('Ссылка кнопки', max_length=200, default='#contact')
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Тариф'
        verbose_name_plural = 'Тарифы'

    def __str__(self):
        return self.name


class TariffFeature(models.Model):
    tariff = models.ForeignKey(Tariff, on_delete=models.CASCADE, related_name='features')
    text = models.TextField('Текст', help_text='Можно использовать HTML: <strong>.')
    included = models.BooleanField('Входит в тариф', default=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Пункт тарифа'
        verbose_name_plural = 'Пункты тарифа'

    def __str__(self):
        return self.text[:60]


# ---------- Форма и заявки ----------
class ContactSettings(SingletonModel):
    title = models.CharField('Заголовок формы', max_length=200, default='Форма заявки')
    image = models.ImageField('Изображение формы', upload_to='contact/', blank=True, null=True)

    recipient_email = models.EmailField(
        'Email для заявок (менеджер)',
        blank=True,
        default='',
        help_text='Куда будет отправлена заявка с формы.',
    )

    manager_email_subject = models.CharField(
        'Тема письма менеджеру',
        max_length=255,
        default='Новая заявка с сайта',
        help_text=EMAIL_VARS_HELP,
    )
    manager_email_body = models.TextField(
        'Текст письма менеджеру',
        blank=True,
        default='Новая заявка с сайта.\n\nИмя: {{ name }}\nEmail: {{ email }}\nТелефон: {{ phone }}\nТариф: {{ tariff }}',
        help_text=EMAIL_VARS_HELP,
    )

    send_client_email = models.BooleanField(
        'Отправлять письмо клиенту',
        default=False,
        help_text='Если включено, клиенту (указавшему email) придёт подтверждение заявки.',
    )
    client_email_subject = models.CharField(
        'Тема письма клиенту',
        max_length=255,
        default='Ваша заявка принята',
        help_text=EMAIL_VARS_HELP,
    )
    client_email_body = models.TextField(
        'Текст письма клиенту',
        blank=True,
        default='{{ name }}, спасибо за заявку!\n\nМы получили вашу заявку и скоро свяжемся с вами.\n\nВаш тариф: {{ tariff }}',
        help_text=EMAIL_VARS_HELP,
    )

    class Meta:
        verbose_name = 'Форма и заявки'
        verbose_name_plural = 'Форма и заявки'

    def __str__(self):
        return 'Форма и заявки'


# ---------- Галерея ----------
class GallerySettings(SingletonModel):
    class Meta:
        verbose_name = 'Галерея'
        verbose_name_plural = 'Галерея'

    def __str__(self):
        return 'Галерея'


class GallerySlide(models.Model):
    settings = models.ForeignKey(GallerySettings, on_delete=models.CASCADE, related_name='slides')
    image = models.ImageField('Изображение', upload_to='gallery/', blank=True, null=True)
    alt = models.CharField('Alt-текст', max_length=255, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Слайд галереи'
        verbose_name_plural = 'Слайды галереи'

    def __str__(self):
        return self.alt or f'Слайд {self.pk}'


# ---------- Соцсети ----------
class SocialSettings(SingletonModel):
    class Meta:
        verbose_name = 'Соцсети'
        verbose_name_plural = 'Соцсети'

    def __str__(self):
        return 'Соцсети'


class SocialLink(models.Model):
    settings = models.ForeignKey(SocialSettings, on_delete=models.CASCADE, related_name='links')
    url = models.URLField('Ссылка', blank=True, default='#')
    label = models.CharField('Название', max_length=100)
    icon = models.ImageField('Иконка', upload_to='social/', blank=True, null=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Соц. ссылка'
        verbose_name_plural = 'Соц. ссылки'

    def __str__(self):
        return self.label


# ---------- Подвал ----------
class FooterSettings(SingletonModel):
    name = models.CharField('Имя в подвале', max_length=200, default='Ксения Постоюк')
    title = models.CharField('Описание в подвале', max_length=200, default='Нутрициолог')

    class Meta:
        verbose_name = 'Подвал'
        verbose_name_plural = 'Подвал'

    def __str__(self):
        return 'Подвал'


# ---------- Заявка ----------
class Lead(models.Model):
    name = models.CharField('Имя', max_length=200)
    email = models.EmailField('Email')
    phone = models.CharField('Телефон', max_length=50)
    tariff = models.ForeignKey(
        Tariff,
        verbose_name='Тариф',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    created_at = models.DateTimeField('Дата', auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f'{self.name} ({self.email})'
