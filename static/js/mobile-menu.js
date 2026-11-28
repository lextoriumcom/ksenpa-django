/**
 * Mobile Menu Implementation
 * Handles mobile navigation menu toggle with smooth animations
 * Includes accessibility features and proper event handling
 */

class MobileMenu {
  constructor() {
    this.menuToggle = document.querySelector('.header__mobile-toggle');
    this.mobileMenu = document.querySelector('.header__mobile-menu');
    this.menuLinks = document.querySelectorAll('.header__mobile-nav-link');
    this.isOpen = false;
    
    this.init();
  }

  init() {
    if (!this.menuToggle || !this.mobileMenu) {
      console.warn('Mobile menu elements not found');
      return;
    }

    this.bindEvents();
    this.setupAccessibility();
  }

  /**
   * Bind all event listeners
   */
  bindEvents() {
    // Toggle menu on button click
    this.menuToggle.addEventListener('click', (e) => {
      e.preventDefault();
      this.toggleMenu();
    });

    // Close menu when clicking on links
    this.menuLinks.forEach(link => {
      link.addEventListener('click', () => {
        this.closeMenu();
      });
    });

    // Close menu on escape key
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && this.isOpen) {
        this.closeMenu();
      }
    });

    // Close menu when clicking outside
    document.addEventListener('click', (e) => {
      if (this.isOpen && !this.mobileMenu.contains(e.target) && !this.menuToggle.contains(e.target)) {
        this.closeMenu();
      }
    });

    // Handle window resize
    window.addEventListener('resize', () => {
      if (window.innerWidth > 768 && this.isOpen) {
        this.closeMenu();
      }
    });
  }

  /**
   * Setup accessibility attributes
   */
  setupAccessibility() {
    this.menuToggle.setAttribute('aria-expanded', 'false');
    this.menuToggle.setAttribute('aria-controls', 'mobile-menu');
    this.mobileMenu.setAttribute('id', 'mobile-menu');
    this.mobileMenu.setAttribute('aria-hidden', 'true');
  }

  /**
   * Toggle menu open/close state
   */
  toggleMenu() {
    if (this.isOpen) {
      this.closeMenu();
    } else {
      this.openMenu();
    }
  }

  /**
   * Open mobile menu with animation
   */
  openMenu() {
    this.isOpen = true;
    
    // Add active classes for animations
    this.menuToggle.classList.add('active');
    this.mobileMenu.classList.add('active');
    
    // Update accessibility attributes
    this.menuToggle.setAttribute('aria-expanded', 'true');
    this.mobileMenu.setAttribute('aria-hidden', 'false');
    
    // Prevent body scroll
    document.body.style.overflow = 'hidden';
    
    // Focus first menu item for accessibility
    setTimeout(() => {
      const firstLink = this.mobileMenu.querySelector('.header__mobile-nav-link');
      if (firstLink) {
        firstLink.focus();
      }
    }, 300);

    // Animate menu items
    this.animateMenuItems(true);
  }

  /**
   * Close mobile menu with animation
   */
  closeMenu() {
    this.isOpen = false;
    
    // Remove active classes
    this.menuToggle.classList.remove('active');
    this.mobileMenu.classList.remove('active');
    
    // Update accessibility attributes
    this.menuToggle.setAttribute('aria-expanded', 'false');
    this.mobileMenu.setAttribute('aria-hidden', 'true');
    
    // Restore body scroll
    document.body.style.overflow = '';
    
    // Return focus to toggle button
    this.menuToggle.focus();

    // Animate menu items
    this.animateMenuItems(false);
  }

  /**
   * Animate menu items with stagger effect
   * @param {boolean} show - Whether to show or hide items
   */
  animateMenuItems(show) {
    const items = this.mobileMenu.querySelectorAll('.header__mobile-nav-item');
    
    items.forEach((item, index) => {
      const delay = show ? index * 100 : (items.length - index - 1) * 50;
      
      setTimeout(() => {
        if (show) {
          item.style.opacity = '1';
          item.style.transform = 'translateY(0)';
        } else {
          item.style.opacity = '0';
          item.style.transform = 'translateY(-20px)';
        }
      }, delay);
    });
  }

  /**
   * Check if menu is currently open
   * @returns {boolean}
   */
  isMenuOpen() {
    return this.isOpen;
  }

  /**
   * Destroy mobile menu and clean up event listeners
   */
  destroy() {
    // Remove event listeners
    this.menuToggle?.removeEventListener('click', this.toggleMenu);
    this.menuLinks.forEach(link => {
      link.removeEventListener('click', this.closeMenu);
    });
    
    // Reset styles
    document.body.style.overflow = '';
    
    // Reset state
    this.isOpen = false;
  }
}

// Initialize mobile menu when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
  window.mobileMenu = new MobileMenu();
});
