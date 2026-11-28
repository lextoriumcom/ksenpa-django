class App {
  constructor() {
    this.init();
  }

  init() {
    this.updateViewportHeight();
    this.bindEvents();
    this.handleScroll();
  }

  bindEvents() {
    window.addEventListener('resize', () => this.updateViewportHeight());
    window.addEventListener('scroll', () => this.handleScroll(), { passive: true });
  }

  updateViewportHeight() {
    document.documentElement.style.setProperty('--vh', `${window.innerHeight * 0.01}px`);
  }

  handleScroll() {
    const header = document.querySelector('.header');

    if (header) {
      header.classList.toggle('scrolled', window.pageYOffset > 50);
    }
  }
}

document.addEventListener('DOMContentLoaded', () => {
  window.app = new App();
});
