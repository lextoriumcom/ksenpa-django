document.addEventListener('DOMContentLoaded', () => {
  const slider = document.querySelector('.gallery__slider');

  if (!slider || typeof Swiper === 'undefined') {
    return;
  }

  window.gallerySwiper = new Swiper(slider, {
    direction: 'horizontal',
    loop: true,
    autoHeight: true,
    slidesPerView: 1,
    spaceBetween: 30,
    centeredSlides: true,
    edgeSwipeDetection: true,
    pauseOnMouseEnter: true,
    autoplay: {
      delay: 5000,
    },
    pagination: {
      el: '.gallery__pagination',
      clickable: true,
    },
    navigation: {
      nextEl: '.gallery__button--next',
      prevEl: '.gallery__button--prev',
    },
    breakpoints: {
      1024: {
        slidesPerView: 3,
      },
    },
    zoom: true,
  });
});
