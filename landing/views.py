import logging

from django.conf import settings
from django.core.mail import send_mail
from django.shortcuts import redirect, render

from .forms import LeadForm
from .models import SiteSettings, Tariff

logger = logging.getLogger(__name__)


def index(request):
    site = SiteSettings.load()
    sent = request.GET.get('sent') == '1'
    form = LeadForm()

    if request.method == 'POST':
        form = LeadForm(request.POST)
        if form.is_valid():
            lead = form.save()
            _send_lead_email(site, lead)
            return redirect('/?sent=1')

    context = {
        'site': site,
        'tariffs': Tariff.objects.all(),
        'form': form,
        'sent': sent,
    }
    return render(request, 'landing/index.html', context)


def _send_lead_email(site, lead):
    if not site.form_email:
        logger.warning('Не задан email для заявок — письмо не отправлено')
        return

    subject = 'Новая заявка с сайта'
    body = (
        f'Имя: {lead.name}\n'
        f'Email: {lead.email}\n'
        f'Телефон: {lead.phone}\n'
        f'Тариф: {lead.tariff.name if lead.tariff else "Не выбран"}\n'
    )
    try:
        send_mail(
            subject,
            body,
            settings.DEFAULT_FROM_EMAIL,
            [site.form_email],
            fail_silently=False,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception('Ошибка отправки письма: %s', exc)
