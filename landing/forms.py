from django import forms

from .models import Lead, Tariff


class LeadForm(forms.ModelForm):
    tariff = forms.ModelChoiceField(
        queryset=Tariff.objects.none(),
        required=False,
        empty_label='— Не выбран —',
        label='Тарифный план',
        widget=forms.Select(attrs={'class': 'contact__input contact__select', 'id': 'tariff'}),
    )

    class Meta:
        model = Lead
        fields = ['email', 'name', 'phone', 'tariff']
        widgets = {
            'email': forms.EmailInput(attrs={
                'class': 'contact__input', 'id': 'email', 'placeholder': 'you@example.com',
            }),
            'name': forms.TextInput(attrs={
                'class': 'contact__input', 'id': 'name', 'placeholder': 'Иван',
            }),
            'phone': forms.TextInput(attrs={
                'class': 'contact__input', 'id': 'phone', 'placeholder': '+7 (900) 000-00-00',
            }),
        }
        labels = {
            'email': 'Ваш Email',
            'name': 'Ваше имя',
            'phone': 'Ваш телефон',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['tariff'].queryset = Tariff.objects.all()

    def clean_phone(self):
        phone = self.cleaned_data.get('phone', '').strip()
        digits = ''.join(ch for ch in phone if ch.isdigit())
        if len(digits) < 10:
            raise forms.ValidationError('Введите корректный номер телефона')
        return phone
