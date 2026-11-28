/**
 * ContactForm — валидация и маска телефона.
 * При успешной валидации форма отправляется обычным POST-запросом на сервер.
 */
class ContactForm {
  constructor() {
    this.form = document.getElementById('contactForm');

    if (!this.form) {
      return;
    }

    this.fields = {
      email: document.getElementById('email'),
      name: document.getElementById('name'),
      phone: document.getElementById('phone'),
    };
    this.errors = {
      email: document.getElementById('emailError'),
      name: document.getElementById('nameError'),
      phone: document.getElementById('phoneError'),
    };

    this.validationRules = {
      email: {
        required: true,
        pattern: /^[^\s@]+@[^\s@]+\.[^\s@]+$/,
        message: 'Введите корректный email адрес',
      },
      name: {
        required: true,
        minLength: 2,
        pattern: /^[а-яёa-z\s-]+$/i,
        message: 'Имя должно содержать только буквы (минимум 2 символа)',
      },
      phone: {
        required: true,
        pattern: /^\+?\d[\d\s\-()]{9,}$/,
        message: 'Введите корректный номер телефона',
      },
    };

    this.init();
  }

  init() {
    this.bindEvents();
    this.setupAccessibility();
  }

  bindEvents() {
    this.form.addEventListener('submit', (event) => this.handleSubmit(event));

    Object.keys(this.fields).forEach((fieldName) => {
      const field = this.fields[fieldName];

      if (!field) {
        return;
      }

      field.addEventListener('input', () => this.validateField(fieldName));
      field.addEventListener('blur', () => this.validateField(fieldName));
      field.addEventListener('focus', () => this.clearFieldError(fieldName));
    });

    this.fields.phone?.addEventListener('input', (event) => this.formatPhoneNumber(event));
  }

  setupAccessibility() {
    Object.keys(this.fields).forEach((fieldName) => {
      const field = this.fields[fieldName];
      const error = this.errors[fieldName];

      if (field && error) {
        field.setAttribute('aria-describedby', error.id);
        error.setAttribute('role', 'alert');
        error.setAttribute('aria-live', 'polite');
      }
    });
  }

  handleSubmit(event) {
    if (!this.validateAllFields()) {
      event.preventDefault();
      this.focusFirstError();
    }
    // При успешной валидации форма отправляется на сервер как обычно.
  }

  validateField(fieldName) {
    const field = this.fields[fieldName];
    const rules = this.validationRules[fieldName];
    const value = field?.value.trim() || '';

    if (rules.required && !value) {
      this.showFieldError(fieldName, 'Это поле обязательно для заполнения');
      return false;
    }

    if (rules.minLength && value.length < rules.minLength) {
      this.showFieldError(fieldName, rules.message);
      return false;
    }

    if (rules.pattern && value && !rules.pattern.test(value)) {
      this.showFieldError(fieldName, rules.message);
      return false;
    }

    this.clearFieldError(fieldName);
    return true;
  }

  validateAllFields() {
    return Object.keys(this.fields).every((fieldName) => this.validateField(fieldName));
  }

  showFieldError(fieldName, message) {
    const field = this.fields[fieldName];
    const error = this.errors[fieldName];

    if (!field || !error) {
      return;
    }

    field.classList.add('error');
    error.textContent = message;
    error.classList.add('show');
  }

  clearFieldError(fieldName) {
    const field = this.fields[fieldName];
    const error = this.errors[fieldName];

    if (!field || !error) {
      return;
    }

    field.classList.remove('error');
    error.classList.remove('show');
    error.textContent = '';
  }

  focusFirstError() {
    const firstInvalid = Object.keys(this.fields).find(
      (fieldName) => !this.validateField(fieldName),
    );
    if (firstInvalid && this.fields[firstInvalid]) {
      this.fields[firstInvalid].focus();
    }
  }

  formatPhoneNumber(event) {
    let value = event.target.value.replace(/\D/g, '');

    if (value.length > 0 && !value.startsWith('7') && !value.startsWith('8')) {
      value = `7${value}`;
    }

    if (value.startsWith('8')) {
      value = `7${value.slice(1)}`;
    }

    let formatted = '+7';
    if (value.length > 1) formatted += ` (${value.slice(1, 4)}`;
    if (value.length > 4) formatted += `) ${value.slice(4, 7)}`;
    if (value.length > 7) formatted += `-${value.slice(7, 9)}`;
    if (value.length > 9) formatted += `-${value.slice(9, 11)}`;

    event.target.value = value.length ? formatted : '';
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.contactForm = new ContactForm();
});
