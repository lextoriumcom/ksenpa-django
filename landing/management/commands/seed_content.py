from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand

from landing.models import (
    GallerySlide,
    HeroFact,
    Method,
    SiteSettings,
    SocialLink,
    Tariff,
    TariffFeature,
)

IMG = settings.STATICFILES_DIRS[0] / 'img'

ABOUT_TEXT = (
    'Я не лечу, я <strong>восстанавливаю</strong> здоровье, ищу исходный, '
    '<strong>природный код</strong><br />'
    'Я не работаю с симптомами, но я их учитываю. Я ищу поломки, причины<br />'
    'и первопричины болезни.<br />'
    'Я работаю со всеми запросами, которые случаются. <strong>Человека<br />'
    'невозможно разделить на какие-то отдельные заболевания,<br />'
    'потому что он - един.</strong><br />'
    'Моя задача восстановить целостное состояние, при котором он будет<br />'
    'здоров.'
)

DISCLAIMER = (
    '<strong>Важно:</strong> Все консультации включают работу с методиками диагностики '
    '(квантовый метод, ХМС, BioACP диагностика). После оплаты с вами свяжется менеджер '
    'для уточнения деталей и записи на консультацию.'
)


def _attach_image(instance, field_name, filename):
    """Копирует дефолтное изображение из static/img в media, если поле пустое."""
    field = getattr(instance, field_name)
    if field:
        return
    src = IMG / filename
    if not src.exists():
        return
    with src.open('rb') as fh:
        field.save(filename, File(fh), save=True)


class Command(BaseCommand):
    help = 'Заполняет лендинг контентом по умолчанию и копирует дефолтные изображения.'

    def handle(self, *args, **options):
        site = SiteSettings.load()
        self._seed_site(site)
        self._seed_hero_facts(site)
        self._seed_methods(site)
        self._seed_tariffs(site)
        self._seed_gallery(site)
        self._seed_socials(site)
        self.stdout.write(self.style.SUCCESS('Контент по умолчанию загружен.'))

    def _seed_site(self, site):
        site.hero_title = 'Ксения Постоюк'
        site.about_text = ABOUT_TEXT
        site.about_name = 'Ксения Постоюк'
        site.telegram_title = 'Смотрите мои гайды в telegram-канале'
        site.telegram_button_text = 'Перейти'
        site.telegram_url = '#'
        site.methods_title = 'Какие методики я использую'
        site.methods_footer_text = (
            'По результатам диагностики составляется индивидуальная программа оздоровления!'
        )
        site.pricing_title = 'Тарифы'
        site.pricing_subtitle = 'Выберите подходящий вариант для достижения ваших целей в здоровье'
        site.pricing_disclaimer = DISCLAIMER
        site.contact_title = 'Форма заявки'
        site.footer_name = 'Ксения Постоюк'
        site.footer_title = 'Нутрициолог'
        site.save()

        _attach_image(site, 'hero_image', 'hero_image.jpg')
        _attach_image(site, 'about_image', 'author-about.png')
        _attach_image(site, 'telegram_qr', 'tg-qrcode.png')
        _attach_image(site, 'contact_image', 'contact-form-image.png')

    def _seed_hero_facts(self, site):
        facts = [
            '✧ 10 лет в сфере ЗОЖ и здоровья',
            '✧ Сертифицированный детский и клинический нутрициолог, health-коуч',
            '✧ Кулинар, мама 4-х детей',
        ]
        for i, text in enumerate(facts):
            obj, _ = HeroFact.objects.get_or_create(settings=site, text=text)
            obj.order = i
            obj.save()

    def _seed_methods(self, site):
        methods = [
            ('Квантовый метод диагностики', 'feature-icon-1.png',
             'Позволяет с точностью определить состояние эмоционального, ментального и физического здоровья.<br />'
             'Показывает токсическую, вирусную, грибковую, паразитарную нагрузку.<br />Дефициты, профициты.'),
            ('Метод ХМС<br />по Осипову', 'feature-icon-2.png',
             'Позволяет определить состояние пристеночной микробиоты тонкого кишечника. Показывает насколько '
             'дружественная флора живет в организме.'),
            ('BioACP®-диагностика (therapy)®', 'feature-icon-3.png',
             'Позволяет с высокой точностью определять особенности физического, психоэмоционального состояния, '
             'состояния гормональной системы.'),
            ('РБТИ', 'benefit-icon-1.png', 'Система биологической ионизации'),
            ('Клинический разбор<br />анализов', 'benefit-icon-2.png', ''),
            ('Физикальная диагностика', 'benefit-icon-3.png',
             'Оценка состояния организма<br />по языку, ногтям и состоянию кожи'),
        ]
        for i, (title, icon, desc) in enumerate(methods):
            obj, _ = Method.objects.get_or_create(settings=site, title=title)
            obj.description = desc
            obj.order = i
            obj.save()
            _attach_image(obj, 'icon', icon)

    def _seed_tariffs(self, site):
        plans = [
            {
                'name': 'БЕЗ АНАЛИЗОВ',
                'price': '5 000 ₽',
                'period': 'однократная консультация',
                'is_featured': False,
                'badge': '',
                'features': [
                    ('<strong>Первичная онлайн-консультация</strong> (до 60 минут)', True),
                    ('<strong>Анализ пищевого дневника</strong> и текущих привычек питания', True),
                    ('<strong>Выявление потенциальных дефицитов</strong> и неочевидных ошибок в рационе', True),
                    ('<strong>Общие базовые рекомендации</strong> по питанию и коррекции образа жизни', True),
                    ('<strong>Ответы на вопросы</strong> по итогам консультации', True),
                    ('<strong>Составление персонализированного плана питания (меню)</strong> с учетом ваших целей, '
                     'предпочтений и графика', False),
                    ('<strong>Полное сопровождение в течение 1 месяца</strong> (через мессенджер)', False),
                    ('<strong>Корректировка плана питания</strong> по мере необходимости (реакция на изменения, '
                     'срывы, новые вопросы)', False),
                    ('<strong>Еженедельный разбор</strong> вашего пищевого дневника и поддержка мотивации', False),
                    ('<strong>Возможность срочной связи</strong> (при необходимости)', False),
                ],
            },
            {
                'name': 'ВЕДЕНИЕ НА 1 МЕСЯЦ',
                'price': '20 000 ₽',
                'period': 'программа на 1 месяц',
                'is_featured': True,
                'badge': 'Популярный',
                'features': [
                    ('<strong>Первичная онлайн-консультация</strong> (до 60 минут)', True),
                    ('<strong>Анализ пищевого дневника</strong> и текущих привычек питания', True),
                    ('<strong>Выявление потенциальных дефицитов</strong> и неочевидных ошибок в рационе', True),
                    ('<strong>Общие базовые рекомендации</strong> по питанию и коррекции образа жизни', True),
                    ('<strong>Ответы на вопросы</strong> по итогам консультации', True),
                    ('<strong>Составление персонализированного плана питания (меню)</strong> с учетом ваших целей, '
                     'предпочтений и графика', True),
                    ('<strong>Полное сопровождение в течение 1 месяца</strong> (через мессенджер)', True),
                    ('<strong>Корректировка плана питания</strong> по мере необходимости (реакция на изменения, '
                     'срывы, новые вопросы)', True),
                    ('<strong>Еженедельный разбор</strong> вашего пищевого дневника и поддержка мотивации', True),
                    ('<strong>Возможность срочной связи</strong> (при необходимости)', True),
                ],
            },
            {
                'name': 'РАСШИФРОВКА АНАЛИЗОВ И ПРОГРАММА',
                'price': '10 000 ₽',
                'period': 'однократная консультация',
                'is_featured': False,
                'badge': '',
                'features': [
                    ('<strong>Углубленный предварительный сбор анамнеза</strong> и изучение ваших анализов', True),
                    ('<strong>Детальная расшифровка анализов</strong> (крови, гормонов и др.) с точки зрения '
                     'нутрициологии', True),
                    ('<strong>Выявление взаимосвязей</strong> между показателями анализов, питанием и симптомами', True),
                    ('<strong>Разработка индивидуальной программы коррекции</strong> (питание, БАДы, добавки) '
                     'сроком на 1 месяц', True),
                    ('<strong>Письменные четкие рекомендации и протокол действий</strong>', True),
                    ('<strong>Консультация-обсуждение</strong> готовой программы и ответы на вопросы', True),
                    ('Видео-консультации раз в 2 недели', True),
                ],
            },
        ]
        for i, plan in enumerate(plans):
            tariff, _ = Tariff.objects.get_or_create(settings=site, name=plan['name'])
            tariff.price = plan['price']
            tariff.period = plan['period']
            tariff.is_featured = plan['is_featured']
            tariff.badge = plan['badge']
            tariff.button_text = 'Выбрать тариф'
            tariff.button_url = '#contact'
            tariff.order = i
            tariff.save()

            tariff.features.all().delete()
            for j, (text, included) in enumerate(plan['features']):
                TariffFeature.objects.create(tariff=tariff, text=text, included=included, order=j)

    def _seed_gallery(self, site):
        for i in range(1, 6):
            alt = f'Фото {i}'
            slide, _ = GallerySlide.objects.get_or_create(settings=site, alt=alt)
            slide.order = i - 1
            slide.save()
            _attach_image(slide, 'image', f'{i}.jpg')

    def _seed_socials(self, site):
        links = [
            ('Telegram', 'social-icon-1.svg'),
            ('WhatsApp', 'social-icon-2.svg'),
        ]
        for i, (label, icon) in enumerate(links):
            obj, _ = SocialLink.objects.get_or_create(settings=site, label=label)
            obj.url = '#'
            obj.order = i
            obj.save()
            _attach_image(obj, 'icon', icon)
