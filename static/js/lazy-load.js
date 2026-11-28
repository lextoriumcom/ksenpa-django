/**
 * Lazy Loading Implementation
 * Handles lazy loading for images and background images
 * Improves page performance by loading images only when needed
 */

class LazyLoader {
  constructor() {
    this.imageObserver = null;
    this.bgObserver = null;
    this.init();
  }

  init() {
    // Check if Intersection Observer is supported
    if ('IntersectionObserver' in window) {
      this.setupImageObserver();
      this.setupBackgroundObserver();
    } else {
      // Fallback for older browsers
      this.loadAllImages();
    }
  }

  /**
   * Setup observer for regular images
   */
  setupImageObserver() {
    const imageObserverConfig = {
      root: null,
      rootMargin: '50px 0px',
      threshold: 0.01
    };

    this.imageObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.loadImage(entry.target);
          this.imageObserver.unobserve(entry.target);
        }
      });
    }, imageObserverConfig);

    // Observe all lazy images
    document.querySelectorAll('.lazy-img').forEach(img => {
      this.imageObserver.observe(img);
    });
  }

  /**
   * Setup observer for background images
   */
  setupBackgroundObserver() {
    const bgObserverConfig = {
      root: null,
      rootMargin: '50px 0px',
      threshold: 0.01
    };

    this.bgObserver = new IntersectionObserver((entries) => {
      entries.forEach(entry => {
        if (entry.isIntersecting) {
          this.loadBackgroundImage(entry.target);
          this.bgObserver.unobserve(entry.target);
        }
      });
    }, bgObserverConfig);

    // Observe all lazy background elements
    document.querySelectorAll('.lazy-bg').forEach(element => {
      this.bgObserver.observe(element);
    });
  }

  /**
   * Load individual image
   * @param {HTMLImageElement} img - Image element to load
   */
  loadImage(img) {
    const src = img.getAttribute('src');
    if (!src) return;

    // Add loading class for animation
    img.classList.add('loading');

    // Create new image to preload
    const imageLoader = new Image();
    
    imageLoader.onload = () => {
      img.classList.remove('loading');
      img.classList.add('loaded');
    };

    imageLoader.onerror = () => {
      img.classList.remove('loading');
      img.classList.add('error');
      console.warn('Failed to load image:', src);
    };

    imageLoader.src = src;
  }

  /**
   * Load background image
   * @param {HTMLElement} element - Element with background image
   */
  loadBackgroundImage(element) {
    const bgUrl = element.getAttribute('data-bg');
    if (!bgUrl) return;

    // Add loading class
    element.classList.add('loading');

    // Create new image to preload background
    const imageLoader = new Image();
    
    imageLoader.onload = () => {
      element.style.backgroundImage = `url(${bgUrl})`;
      element.classList.remove('loading');
      element.classList.add('loaded');
    };

    imageLoader.onerror = () => {
      element.classList.remove('loading');
      element.classList.add('error');
      console.warn('Failed to load background image:', bgUrl);
    };

    imageLoader.src = bgUrl;
  }

  /**
   * Fallback: Load all images immediately
   * Used when Intersection Observer is not supported
   */
  loadAllImages() {
    // Load regular images
    document.querySelectorAll('.lazy-img').forEach(img => {
      this.loadImage(img);
    });

    // Load background images
    document.querySelectorAll('.lazy-bg').forEach(element => {
      this.loadBackgroundImage(element);
    });
  }

  /**
   * Manually trigger loading of specific element
   * @param {HTMLElement} element - Element to load
   */
  loadElement(element) {
    if (element.classList.contains('lazy-img')) {
      this.loadImage(element);
    } else if (element.classList.contains('lazy-bg')) {
      this.loadBackgroundImage(element);
    }
  }

  /**
   * Destroy observers and clean up
   */
  destroy() {
    if (this.imageObserver) {
      this.imageObserver.disconnect();
      this.imageObserver = null;
    }
    
    if (this.bgObserver) {
      this.bgObserver.disconnect();
      this.bgObserver = null;
    }
  }
}

// Initialize lazy loader when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  window.lazyLoader = new LazyLoader();
});
