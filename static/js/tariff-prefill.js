/**
 * TariffPrefill — при клике на карточку тарифа подставляет выбранный тариф
 * в select формы и плавно скроллит к форме (скролл делает smooth-scroll.js).
 */
document.addEventListener('DOMContentLoaded', () => {
  const select = document.getElementById('tariff');

  if (!select) {
    return;
  }

  document.querySelectorAll('[data-tariff-id]').forEach((button) => {
    button.addEventListener('click', () => {
      const tariffId = button.getAttribute('data-tariff-id');

      if (!tariffId) {
        return;
      }

      const option = Array.from(select.options).find((opt) => opt.value === tariffId);

      if (option) {
        select.value = tariffId;
      }
    });
  });
});
