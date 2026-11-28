from django.db import models


class SiteSettings(models.Model):
    """Одиночная запись с настройками лендинга (всегда pk=1)."""

    # Первый экран
    hero_title = models.CharField('Заголовок', max_length=200, default='Ксения Постоюк')
    hero_image = models.ImageField('Фото', upload_to='hero/', blank=True, null=True)

    # Обо мне
    about_text = models.TextField(
        'Текст',
        blank=True,
        default='Я не лечу, я <strong>восстанавливаю</strong> здоровье, ищу исходный, <strong>природный код</strong><br />'
                'Я не работаю с симптомами, но я их учитываю. Я ищу поломки, причины<br />и первопричины болезни.',
        help_text='Можно использовать HTML: <strong> и <br /> для переноса строк.',
    )
    about_name = models.CharField('Имя', max_length=200, default='Ксения Постоюк')
    about_image = models.ImageField('Фото', upload_to='about/', blank=True, null=True)
    telegram_qr = models.ImageField('QR-код Telegram', upload_to='about/', blank=True, null=True)
    telegram_title = models.CharField('Заголовок Telegram', max_length=255, default='Смотрите мои гайды в telegram-канале')
    telegram_button_text = models.CharField('Текст кнопки Telegram', max_length=100, default='Перейти')
    telegram_url = models.URLField('Ссылка Telegram', blank=True, default='#')

    # Методики
    methods_title = models.CharField('Заголовок методик', max_length=255, default='Какие методики я использую')
    methods_footer_text = models.CharField(
        'Финальный текст методик',
        max_length=300,
        default='По результатам диагностики составляется индивидуальная программа оздоровления!',
    )

    # Тарифы
    pricing_title = models.CharField('Заголовок тарифов', max_length=200, default='Тарифы')
    pricing_subtitle = models.CharField(
        'Подзаголовок тарифов',
        max_length=300,
        default='Выберите подходящий вариант для достижения ваших целей в здоровье',
    )
    pricing_disclaimer = models.TextField(
        'Примечание под тарифами',
        blank=True,
        default='<strong>Важно:</strong> Все консультации включают работу с методиками диагностики (квантовый метод, '
                'ХМС, BioACP диагностика). После оплаты с вами свяжется менеджер для уточнения деталей и записи на '
                'консультацию.',
    )

    # Форма
    contact_image = models.ImageField('Изображение формы', upload_to='contact/', blank=True, null=True)
    contact_title = models.CharField('Заголовок формы', max_length=200, default='Форма заявки')
    form_email = models.EmailField(
        'Email для заявок',
        blank=True,
        default='',
        help_text='На этот адрес будут приходить заявки с формы.',
    )

    # Подвал
    footer_name = models.CharField('Имя в подвале', max_length=200, default='Ксения Постоюк')
    footer_title = models.CharField('Описание в подвале', max_length=200, default='Нутрициолог')

    class Meta:
        verbose_name = 'Настройки сайта'
        verbose_name_plural = 'Настройки сайта'

    def __str__(self):
        return 'Настройки сайта'

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, _ = cls.objects.get_or_create(pk=1)
        return obj


class HeroFact(models.Model):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name='hero_facts')
    text = models.CharField('Текст', max_length=255)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Факт'
        verbose_name_plural = 'Факты'

    def __str__(self):
        return self.text


class Method(models.Model):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name='methods')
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


class Tariff(models.Model):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name='tariffs')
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


class GallerySlide(models.Model):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name='gallery_slides')
    image = models.ImageField('Изображение', upload_to='gallery/', blank=True, null=True)
    alt = models.CharField('Alt-текст', max_length=255, blank=True)
    order = models.PositiveIntegerField('Порядок', default=0)

    class Meta:
        ordering = ['order', 'id']
        verbose_name = 'Слайд галереи'
        verbose_name_plural = 'Слайды галереи'

    def __str__(self):
        return self.alt or f'Слайд {self.pk}'


class SocialLink(models.Model):
    settings = models.ForeignKey(SiteSettings, on_delete=models.CASCADE, related_name='social_links')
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
