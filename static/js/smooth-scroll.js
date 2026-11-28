/**
 * Smooth Scroll Implementation
 * Handles smooth scrolling for anchor links with offset for fixed header
 * Includes easing functions and proper URL hash handling
 */

class SmoothScroll {
  constructor() {
    this.headerHeight = 50; // Fixed header height
    this.duration = 800; // Animation duration in ms
    this.easing = 'easeInOutCubic'; // Easing function name
    this.isScrolling = false;
    
    this.init();
  }

  init() {
    this.bindEvents();
    this.handleInitialHash();
  }

  /**
   * Bind event listeners
   */
  bindEvents() {
    // Handle anchor link clicks
    document.addEventListener('click', (e) => {
      const link = e.target.closest('a[href^="#"]');
      if (link && link.getAttribute('href') !== '#') {
        e.preventDefault();
        this.scrollToTarget(link.getAttribute('href'));
      }
    });

    // Update URL hash during scroll
    window.addEventListener('scroll', () => {
      if (!this.isScrolling) {
        this.updateActiveSection();
      }
    });
  }

  /**
   * Handle initial page load with hash
   */
  handleInitialHash() {
    if (window.location.hash) {
      // Delay to ensure page is fully loaded
      setTimeout(() => {
        this.scrollToTarget(window.location.hash, false);
      }, 100);
    }
  }

  /**
   * Scroll to target element
   * @param {string} target - Target selector or hash
   * @param {boolean} updateHash - Whether to update URL hash
   */
  scrollToTarget(target, updateHash = true) {
    const targetElement = document.querySelector(target);
    
    if (!targetElement) {
      console.warn(`Target element not found: ${target}`);
      return;
    }

    const targetPosition = this.getTargetPosition(targetElement);
    const startPosition = window.pageYOffset;
    const distance = targetPosition - startPosition;
    
    if (Math.abs(distance) < 10) {
      // Already at target position
      return;
    }

    this.isScrolling = true;
    
    // Update URL hash
    if (updateHash && target.startsWith('#')) {
      history.pushState(null, null, target);
    }

    // Animate scroll
    this.animateScroll(startPosition, distance, this.duration);
  }

  /**
   * Get target scroll position with header offset
   * @param {HTMLElement} element - Target element
   * @returns {number} - Target scroll position
   */
  getTargetPosition(element) {
    const elementTop = element.getBoundingClientRect().top + window.pageYOffset;
    return Math.max(0, elementTop - this.headerHeight - 20); // Extra 20px padding
  }

  /**
   * Animate scroll with easing
   * @param {number} start - Start position
   * @param {number} distance - Distance to scroll
   * @param {number} duration - Animation duration
   */
  animateScroll(start, distance, duration) {
    let startTime = null;

    const animation = (currentTime) => {
      if (startTime === null) startTime = currentTime;
      
      const timeElapsed = currentTime - startTime;
      const progress = Math.min(timeElapsed / duration, 1);
      
      const easedProgress = this.easingFunctions[this.easing](progress);
      const currentPosition = start + (distance * easedProgress);
      
      window.scrollTo(0, currentPosition);
      
      if (progress < 1) {
        requestAnimationFrame(animation);
      } else {
        this.isScrolling = false;
      }
    };

    requestAnimationFrame(animation);
  }

  /**
   * Update active section based on scroll position
   */
  updateActiveSection() {
    const sections = document.querySelectorAll('section[id]');
    const scrollPosition = window.pageYOffset + this.headerHeight + 100;
    
    let activeSection = null;
    
    sections.forEach(section => {
      const sectionTop = section.offsetTop;
      const sectionBottom = sectionTop + section.offsetHeight;
      
      if (scrollPosition >= sectionTop && scrollPosition < sectionBottom) {
        activeSection = section;
      }
    });
    
    if (activeSection) {
      const hash = `#${activeSection.id}`;
      
      // Update navigation active states
      this.updateNavigationStates(hash);
      
      // Update URL hash without triggering scroll
      if (window.location.hash !== hash) {
        history.replaceState(null, null, hash);
      }
    }
  }

  /**
   * Update navigation link active states
   * @param {string} activeHash - Currently active section hash
   */
  updateNavigationStates(activeHash) {
    const navLinks = document.querySelectorAll('a[href^="#"]');
    
    navLinks.forEach(link => {
      const href = link.getAttribute('href');
      link.classList.toggle('active', href === activeHash);
    });
  }

  /**
   * Easing functions for smooth animations
   */
  easingFunctions = {
    linear: (t) => t,
    
    easeInQuad: (t) => t * t,
    easeOutQuad: (t) => t * (2 - t),
    easeInOutQuad: (t) => t < 0.5 ? 2 * t * t : -1 + (4 - 2 * t) * t,
    
    easeInCubic: (t) => t * t * t,
    easeOutCubic: (t) => (--t) * t * t + 1,
    easeInOutCubic: (t) => t < 0.5 ? 4 * t * t * t : (t - 1) * (2 * t - 2) * (2 * t - 2) + 1,
    
    easeInQuart: (t) => t * t * t * t,
    easeOutQuart: (t) => 1 - (--t) * t * t * t,
    easeInOutQuart: (t) => t < 0.5 ? 8 * t * t * t * t : 1 - 8 * (--t) * t * t * t,
    
    easeInQuint: (t) => t * t * t * t * t,
    easeOutQuint: (t) => 1 + (--t) * t * t * t * t,
    easeInOutQuint: (t) => t < 0.5 ? 16 * t * t * t * t * t : 1 + 16 * (--t) * t * t * t * t
  };

  /**
   * Scroll to top of page
   */
  scrollToTop() {
    this.animateScroll(window.pageYOffset, -window.pageYOffset, this.duration);
  }

  /**
   * Check if element is in viewport
   * @param {HTMLElement} element - Element to check
   * @returns {boolean} - Whether element is in viewport
   */
  isInViewport(element) {
    const rect = element.getBoundingClientRect();
    return (
      rect.top >= 0 &&
      rect.left >= 0 &&
      rect.bottom <= (window.innerHeight || document.documentElement.clientHeight) &&
      rect.right <= (window.innerWidth || document.documentElement.clientWidth)
    );
  }

  /**
   * Get current scroll progress (0-1)
   * @returns {number} - Scroll progress
   */
  getScrollProgress() {
    const scrollTop = window.pageYOffset;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    return Math.min(scrollTop / docHeight, 1);
  }

  /**
   * Destroy smooth scroll and clean up
   */
  destroy() {
    // Remove event listeners would be handled by removing the click listener
    // Reset scroll behavior
    document.documentElement.style.scrollBehavior = '';
    this.isScrolling = false;
  }
}

// Initialize smooth scroll when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  window.smoothScroll = new SmoothScroll();
});
