(() => {
  const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const menuButton = document.querySelector('.menu-button');
  const navigation = document.querySelector('.primary-navigation');
  const navDropdowns = [...document.querySelectorAll('.nav-dropdown')];
  const desktopDropdowns = window.matchMedia('(min-width: 901px)');

  if (menuButton && navigation) {
    menuButton.addEventListener('click', () => {
      const isOpen = navigation.classList.toggle('is-open');
      menuButton.setAttribute('aria-expanded', String(isOpen));
    });

    navigation.querySelectorAll('a').forEach((link) => {
      link.addEventListener('click', () => {
        navigation.classList.remove('is-open');
        menuButton.setAttribute('aria-expanded', 'false');
        navigation.querySelectorAll('.nav-dropdown.is-open').forEach((dropdown) => {
          dropdown.classList.remove('is-open');
          dropdown.querySelector('.nav-dropdown__toggle')?.setAttribute('aria-expanded', 'false');
        });
      });
    });
  }

  if (navDropdowns.length) {
    let keyboardNavigation = false;
    const setDropdownState = (dropdown, isOpen) => {
      dropdown.classList.toggle('is-open', isOpen);
      dropdown.querySelector('.nav-dropdown__toggle')?.setAttribute('aria-expanded', String(isOpen));
    };
    const closeDropdownsExcept = (activeDropdown) => {
      navDropdowns.forEach((dropdown) => {
        if (dropdown === activeDropdown) return;
        setDropdownState(dropdown, false);
      });
    };

    document.addEventListener('keydown', () => {
      keyboardNavigation = true;
    });
    document.addEventListener('pointerdown', () => {
      keyboardNavigation = false;
    });

    navDropdowns.forEach((dropdown) => {
      const panel = dropdown.querySelector('.nav-dropdown__panel');
      let closeTimer = null;
      const cancelPendingClose = () => {
        if (closeTimer !== null) window.clearTimeout(closeTimer);
        closeTimer = null;
      };
      const closeAfterPointerLeaves = (event) => {
        if (!desktopDropdowns.matches || event.pointerType === 'touch') return;
        cancelPendingClose();
        /* This lets the pointer cross from the trigger into the floating panel. */
        closeTimer = window.setTimeout(() => {
          if (!dropdown.matches(':hover')) setDropdownState(dropdown, false);
          closeTimer = null;
        }, 180);
      };

      dropdown.addEventListener('pointerenter', (event) => {
        if (!desktopDropdowns.matches || event.pointerType === 'touch') return;
        cancelPendingClose();
        closeDropdownsExcept(dropdown);
        setDropdownState(dropdown, true);
      });

      dropdown.addEventListener('pointerleave', closeAfterPointerLeaves);
      panel?.addEventListener('pointerenter', (event) => {
        if (!desktopDropdowns.matches || event.pointerType === 'touch') return;
        cancelPendingClose();
        setDropdownState(dropdown, true);
      });
      panel?.addEventListener('pointerleave', closeAfterPointerLeaves);

      dropdown.addEventListener('focusin', () => {
        if (!desktopDropdowns.matches || !keyboardNavigation) return;
        cancelPendingClose();
        closeDropdownsExcept(dropdown);
        setDropdownState(dropdown, true);
      });

      dropdown.addEventListener('focusout', (event) => {
        if (!desktopDropdowns.matches || dropdown.contains(event.relatedTarget)) return;
        setDropdownState(dropdown, false);
      });

      dropdown.querySelector('.nav-dropdown__toggle')?.addEventListener('click', (event) => {
        cancelPendingClose();
        if (desktopDropdowns.matches) {
          if (!keyboardNavigation) setDropdownState(dropdown, true);
          return;
        }
        event.preventDefault();
        const isOpen = !dropdown.classList.contains('is-open');
        closeDropdownsExcept(dropdown);
        setDropdownState(dropdown, isOpen);
      });
    });

    document.addEventListener('keydown', (event) => {
      if (event.key !== 'Escape') return;
      const openDropdown = navDropdowns.find((dropdown) => dropdown.classList.contains('is-open'));
      if (!openDropdown) return;
      setDropdownState(openDropdown, false);
      openDropdown.querySelector('.nav-dropdown__toggle')?.focus();
    });

    desktopDropdowns.addEventListener('change', () => {
      navDropdowns.forEach((dropdown) => {
        setDropdownState(dropdown, false);
      });
    });
  }

  document.querySelectorAll('[data-notice-ticker]').forEach((ticker) => {
    const items = [...ticker.querySelectorAll('.home-latest__item')];
    if (!items.length) return;

    const makeRepeat = (item) => {
      const repeat = item.cloneNode(true);
      repeat.classList.add('is-repeat');
      repeat.setAttribute('aria-hidden', 'true');
      if (repeat.matches('a')) repeat.setAttribute('tabindex', '-1');
      return repeat;
    };
    const track = document.createElement('div');
    track.className = 'home-latest__track';
    const firstRun = document.createElement('div');
    firstRun.className = 'home-latest__run';
    const secondRun = document.createElement('div');
    secondRun.className = 'home-latest__run';

    items.forEach((item) => {
      item.classList.remove('is-active', 'is-leaving');
      item.removeAttribute('aria-hidden');
      firstRun.appendChild(item);
    });

    track.append(firstRun, secondRun);
    ticker.replaceChildren(track);

    // Fill one complete run beyond the visible strip.  Two identical runs can
    // then move from 0 to -50% without a blank gap or a visible restart.
    const originalItems = [...firstRun.children];
    let safety = 0;
    while (firstRun.scrollWidth < ticker.clientWidth + 96 && safety < 12) {
      originalItems.forEach((item) => firstRun.appendChild(makeRepeat(item)));
      safety += 1;
    }
    [...firstRun.children].forEach((item) => secondRun.appendChild(makeRepeat(item)));

    // Use a small JavaScript motion loop rather than relying only on a CSS
    // keyframe. This keeps the ticker visibly moving in browsers that reduce
    // or pause CSS animations.
    ticker.classList.add('is-marquee', 'is-js-marquee');
    const runWidth = firstRun.getBoundingClientRect().width;
    const pixelsPerSecond = 42;
    let offset = 0;
    let lastFrame = window.performance.now();
    const moveTicker = (now) => {
      const elapsed = Math.min((now - lastFrame) / 1000, 0.08);
      lastFrame = now;
      offset -= pixelsPerSecond * elapsed;
      if (-offset >= runWidth) offset += runWidth;
      track.style.transform = `translate3d(${offset}px, 0, 0)`;
      window.requestAnimationFrame(moveTicker);
    };
    window.requestAnimationFrame(moveTicker);
  });

  const devanagariDigits = '०१२३४५६७८९';
  const startMetricCounter = (counter) => {
    if (counter.dataset.counterRunning === 'true') return;
    const original = String(counter.dataset.counter || counter.textContent).trim();
    const normalized = original
      .replace(/[०-९]/g, (digit) => String(devanagariDigits.indexOf(digit)))
      .replace(/,/g, '');

    // Keep useful approved text such as "Rs. " or "+" while animating the
    // numeric part. This lets values like "1000+" count as well.
    const numberParts = normalized.match(/^([^\d]*)(\d+(?:\.\d+)?)(.*)$/);
    if (!numberParts) return;

    const [, prefix, numericValue, suffix] = numberParts;
    const finalValue = Number(numericValue);
    const decimals = (numericValue.split('.')[1] || '').length;
    const useDevanagari = /[०-९]/.test(original);
    const displayValue = (value) => {
      const plainValue = decimals ? value.toFixed(decimals) : String(Math.floor(value));
      const digits = useDevanagari
        ? plainValue.replace(/\d/g, (digit) => devanagariDigits[Number(digit)])
        : plainValue;
      return `${prefix}${digits}${suffix}`;
    };

    if (!Number.isFinite(finalValue)) {
      counter.textContent = original;
      return;
    }

    counter.dataset.counterRunning = 'true';
    const duration = 2600;
    const startedAt = window.performance.now();
    const animate = (now) => {
      const progress = Math.min((now - startedAt) / duration, 1);
      const eased = 1 - Math.pow(1 - progress, 3);
      counter.textContent = displayValue(finalValue * eased);
      if (progress < 1) {
        window.requestAnimationFrame(animate);
      } else {
        counter.textContent = original;
        delete counter.dataset.counterRunning;
      }
    };
    counter.textContent = displayValue(0);
    window.requestAnimationFrame(animate);
  };

  const metricCounters = [...document.querySelectorAll('[data-counter]')];
  // Show a true count-up effect even when the device has reduced-motion
  // enabled: this is an approved, short information animation rather than
  // decorative continuous motion.
  metricCounters.forEach((counter) => {
    const original = String(counter.dataset.counter || counter.textContent).trim();
    const normalized = original
      .replace(/[०-९]/g, (digit) => String(devanagariDigits.indexOf(digit)))
      .replace(/,/g, '');
    const parts = normalized.match(/^([^\d]*)(\d+(?:\.\d+)?)(.*)$/);
    if (parts) counter.textContent = `${parts[1]}0${parts[3]}`;
  });
  if ('IntersectionObserver' in window) {
    const metricObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        startMetricCounter(entry.target);
      });
    }, { threshold: 0.12 });
    metricCounters.forEach((counter) => metricObserver.observe(counter));
  } else {
    metricCounters.forEach(startMetricCounter);
  }

  // Browsers may restore the home page from their back/forward cache without
  // reloading JavaScript. Start the visible counters again in that case.
  window.addEventListener('pageshow', (event) => {
    if (!event.persisted) return;
    metricCounters.forEach((counter) => startMetricCounter(counter));
  });

  // On phones, bring each service facility card into view with a small,
  // deliberate zoom. The class is added only when the card reaches the screen.
  const mobileServiceCards = [...document.querySelectorAll('.feature-service-card')];
  const mobileCardQuery = window.matchMedia('(max-width: 560px)');
  if (mobileServiceCards.length && mobileCardQuery.matches && 'IntersectionObserver' in window) {
    const serviceCardObserver = new IntersectionObserver((entries, observer) => {
      entries.forEach((entry) => {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('is-mobile-visible');
        observer.unobserve(entry.target);
      });
    }, { threshold: 0.14 });
    mobileServiceCards.forEach((card) => serviceCardObserver.observe(card));
  } else if (mobileCardQuery.matches) {
    mobileServiceCards.forEach((card) => card.classList.add('is-mobile-visible'));
  }

  const readCarouselInterval = (carousel, fallback) => {
    const configured = Number(
      carousel.dataset.carouselInterval
      || carousel.dataset.photoCarouselInterval
      || carousel.dataset.interval
    );
    return Number.isFinite(configured) && configured >= 500 ? configured : fallback;
  };

  const initialiseCarousel = ({
    rootSelector,
    slideSelector,
    dotSelector,
    previousSelector,
    nextSelector,
    defaultInterval,
    pauseOnHover = true,
    forceRotation = false,
  }) => {
    document.querySelectorAll(rootSelector).forEach((carousel) => {
      const slides = [...carousel.querySelectorAll(slideSelector)];
      const dots = [...carousel.querySelectorAll(dotSelector)];
      const previous = carousel.querySelector(previousSelector);
      const next = carousel.querySelector(nextSelector);
      if (!slides.length) return;

      let current = Math.max(0, slides.findIndex((slide) => slide.classList.contains('is-active')));
      if (carousel.dataset.randomStart === 'true' && slides.length > 1) {
        current = Math.floor(Math.random() * slides.length);
      }
      let intervalId = null;
      const showSlide = (index) => {
        current = (index + slides.length) % slides.length;
        slides.forEach((slide, slideIndex) => {
          const active = slideIndex === current;
          slide.classList.toggle('is-active', active);
          slide.setAttribute('aria-hidden', String(!active));
        });
        dots.forEach((dot, dotIndex) => {
          const active = dotIndex === current;
          dot.classList.toggle('is-active', active);
          dot.setAttribute('aria-current', active ? 'true' : 'false');
        });
      };
      const stopRotation = () => {
        if (intervalId !== null) window.clearInterval(intervalId);
        intervalId = null;
      };
      const startRotation = () => {
        if ((reduceMotion && !forceRotation) || slides.length < 2) return;
        stopRotation();
        intervalId = window.setInterval(
          () => showSlide(current + 1),
          readCarouselInterval(carousel, defaultInterval),
        );
      };

      showSlide(current);
      if (slides.length < 2) return;

      previous?.addEventListener('click', () => { showSlide(current - 1); startRotation(); });
      next?.addEventListener('click', () => { showSlide(current + 1); startRotation(); });
      dots.forEach((dot, index) => dot.addEventListener('click', () => { showSlide(index); startRotation(); }));
      if (pauseOnHover) {
        carousel.addEventListener('pointerenter', stopRotation);
        carousel.addEventListener('pointerleave', startRotation);
        carousel.addEventListener('focusin', stopRotation);
        carousel.addEventListener('focusout', (event) => {
          if (!carousel.contains(event.relatedTarget)) startRotation();
        });
      }
      startRotation();
    });
  };

  initialiseCarousel({
    rootSelector: '[data-carousel]',
    slideSelector: '.hero-slide',
    dotSelector: '[data-carousel-dot]',
    previousSelector: '[data-carousel-previous]',
    nextSelector: '[data-carousel-next]',
    defaultInterval: 6500,
  });

  initialiseCarousel({
    rootSelector: '[data-photo-carousel]',
    slideSelector: '.home-photo-slide',
    dotSelector: '[data-photo-carousel-dot]',
    previousSelector: '[data-photo-carousel-previous]',
    nextSelector: '[data-photo-carousel-next]',
    defaultInterval: 2200,
    pauseOnHover: false,
    forceRotation: true,
  });

  initialiseCarousel({
    rootSelector: '[data-inner-hero-carousel]',
    slideSelector: '.inner-hero__slide',
    dotSelector: '[data-inner-hero-dot]',
    previousSelector: '[data-inner-hero-previous]',
    nextSelector: '[data-inner-hero-next]',
    defaultInterval: 500,
    pauseOnHover: false,
    forceRotation: true,
  });

  document.querySelectorAll('[data-testimonial-carousel]').forEach((container) => {
    const cards = [...container.querySelectorAll('.testimonial-card')];
    if (cards.length < 2) return;
    let current = 0;
    if (!reduceMotion) {
      window.setInterval(() => {
        cards[current].classList.remove('is-active');
        current = (current + 1) % cards.length;
        cards[current].classList.add('is-active');
      }, 7000);
    }
  });

  const homePopup = document.querySelector('[data-home-popup]');
  // Notice alerts are intentionally reserved for an actual browser refresh
  // (F5 / Ctrl+R).  Normal navigation to Home or switching language must not
  // interrupt the visitor with the alert again.
  const navigationEntry = performance.getEntriesByType?.('navigation')?.[0];
  const openedByRefresh = navigationEntry?.type === 'reload';
  if (typeof HTMLDialogElement !== 'undefined'
      && homePopup instanceof HTMLDialogElement
      && typeof homePopup.showModal === 'function'
      && openedByRefresh) {
    const closeHomePopup = () => {
      if (homePopup.open) homePopup.close();
    };

    homePopup.addEventListener('close', () => {
      document.body.classList.remove('has-home-popup');
    });

    homePopup.addEventListener('cancel', () => {
      document.body.classList.remove('has-home-popup');
    });

    homePopup.addEventListener('click', (event) => {
      const bounds = homePopup.getBoundingClientRect();
      const clickedOutsideDialog = event.clientX < bounds.left
        || event.clientX > bounds.right
        || event.clientY < bounds.top
        || event.clientY > bounds.bottom;
      if (clickedOutsideDialog) closeHomePopup();
    });

    homePopup.showModal();
    document.body.classList.add('has-home-popup');
    window.requestAnimationFrame(() => {
      homePopup.querySelector('[data-home-popup-close]')?.focus();
    });
  }
})();
