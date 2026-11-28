import logging

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import LeadForm
from .models import (
    AboutSettings,
    ContactSettings,
    FooterSettings,
    GallerySettings,
    HeroSettings,
    MethodsSettings,
    PricingSettings,
    SocialSettings,
    Tariff,
)

logger = logging.getLogger(__name__)


def _render_email_template(text, lead):
    """Подставляет переменные вида {{ name }} в текст письма."""
    if not text:
        return text
    tariff = lead.tariff
    values = {
        'name': lead.name,
        'email': lead.email,
        'phone': lead.phone,
        'tariff': tariff.name if tariff else 'Не выбран',
        'tariff_price': tariff.price if tariff else '—',
        'tariff_period': tariff.period if tariff else '—',
        'created_at': lead.created_at.strftime('%d.%m.%Y %H:%M'),
    }
    for key, value in values.items():
        text = text.replace('{{ %s }}' % key, str(value))
    return text


def index(request):
    sent = request.GET.get('sent') == '1'
    form = LeadForm()

    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            _send_lead_emails(lead)
            return redirect('/?sent=1')

    context = {
        'hero': HeroSettings.load(),
        'about': AboutSettings.load(),
        'methods': MethodsSettings.load(),
        'pricing': PricingSettings.load(),
        'contact': ContactSettings.load(),
        'gallery': GallerySettings.load(),
        'social': SocialSettings.load(),
        'footer': FooterSettings.load(),
        'tariffs': Tariff.objects.all(),
        'form': form,
        'sent': sent,
    }
    return render(request, 'landing/index.html', context)


def _send_lead_emails(lead):
    contact = ContactSettings.load()

    # Письмо менеджеру
    if not contact.recipient_email:
        logger.warning('Не задан email для заявок — письмо менеджеру не отправлено')
    else:
        subject = _render_email_template(contact.manager_email_subject, lead) or 'Новая заявка с сайта'
        body = _render_email_template(contact.manager_email_body, lead)
        if not body:
            tariff = lead.tariff.name if lead.tariff else 'Не выбран'
            body = f'Имя: {lead.name}\nEmail: {lead.email}\nТелефон: {lead.phone}\nТариф: {tariff}'
        try:
            send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [contact.recipient_email], fail_silently=False)
        except Exception as exc:  # noqa: BLE001
            logger.exception('Ошибка отправки письма менеджеру: %s', exc)

    # Письмо клиенту
    if contact.send_client_email and lead.email:
        subject = _render_email_template(contact.client_email_subject, lead) or 'Ваша заявка принята'
        body = _render_email_template(contact.client_email_body, lead)
        if body:
            try:
                send_mail(subject, body, settings.DEFAULT_FROM_EMAIL, [lead.email], fail_silently=False)
            except Exception as exc:  # noqa: BLE001
                logger.exception('Ошибка отправки письма клиенту: %s', exc)
