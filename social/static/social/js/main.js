/**
 * SocialSphere — Main JavaScript
 * CodeAlpha Full Stack Development Internship Task 2
 * Vanilla JS only — no frameworks
 */

'use strict';

/* ── Utility helpers ──────────────────────────────────────── */

/**
 * Get CSRF token from cookie (required for Django AJAX POST).
 */
function getCsrfToken() {
  const name = 'csrftoken';
  const cookies = document.cookie.split(';');
  for (let c of cookies) {
    c = c.trim();
    if (c.startsWith(name + '=')) {
      return decodeURIComponent(c.slice(name.length + 1));
    }
  }
  // Fallback: read from DOM
  const el = document.querySelector('[name=csrfmiddlewaretoken]');
  return el ? el.value : '';
}

/**
 * Simple AJAX POST helper.
 */
function ajaxPost(url, data = {}) {
  return fetch(url, {
    method: 'POST',
    headers: {
      'X-CSRFToken': getCsrfToken(),
      'X-Requested-With': 'XMLHttpRequest',
      'Content-Type': 'application/x-www-form-urlencoded',
    },
    body: new URLSearchParams(data),
    credentials: 'same-origin',
  }).then(r => {
    if (!r.ok) throw new Error('Network response was not ok: ' + r.status);
    return r.json();
  });
}

/* ── 1. Mobile Navigation ─────────────────────────────────── */
function initMobileNav() {
  const hamburger = document.getElementById('nav-hamburger');
  const navLinks  = document.getElementById('nav-links');
  if (!hamburger || !navLinks) return;

  hamburger.addEventListener('click', () => {
    const isOpen = navLinks.classList.toggle('open');
    hamburger.setAttribute('aria-expanded', String(isOpen));

    // Animate hamburger lines to ✕
    const lines = hamburger.querySelectorAll('.hamburger-line');
    if (isOpen) {
      lines[0] && (lines[0].style.transform = 'translateY(7px) rotate(45deg)');
      lines[1] && (lines[1].style.opacity = '0');
      lines[2] && (lines[2].style.transform = 'translateY(-7px) rotate(-45deg)');
    } else {
      lines.forEach(l => { l.style.transform = ''; l.style.opacity = ''; });
    }
  });

  // Close on outside click
  document.addEventListener('click', (e) => {
    if (!hamburger.contains(e.target) && !navLinks.contains(e.target)) {
      navLinks.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      hamburger.querySelectorAll('.hamburger-line').forEach(l => {
        l.style.transform = '';
        l.style.opacity = '';
      });
    }
  });

  // Close on Escape
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && navLinks.classList.contains('open')) {
      navLinks.classList.remove('open');
      hamburger.setAttribute('aria-expanded', 'false');
      hamburger.focus();
    }
  });
}

/* ── 2. Auto-dismiss Flash Messages ──────────────────────── */
function initMessages() {
  const messages = document.querySelectorAll('[data-message]');
  messages.forEach((msg, idx) => {
    // Auto-dismiss after 5 s (staggered)
    setTimeout(() => {
      msg.style.transition = 'opacity 0.4s, transform 0.4s';
      msg.style.opacity = '0';
      msg.style.transform = 'translateX(100%)';
      setTimeout(() => msg.remove(), 400);
    }, 4000 + idx * 500);
  });
}

/* ── 3. Character Counters ────────────────────────────────── */
function initCharCounters() {
  const counters = document.querySelectorAll('.char-counter[data-target]');
  counters.forEach(counter => {
    const targetId = counter.dataset.target;
    const max = parseInt(counter.dataset.max, 10) || 0;
    const input = document.getElementById(targetId);
    if (!input) return;

    function update() {
      const len = input.value.length;
      counter.textContent = `${len}/${max}`;
      counter.classList.remove('warning', 'danger');
      if (len >= max) {
        counter.classList.add('danger');
      } else if (len >= max * 0.9) {
        counter.classList.add('warning');
      }
    }

    update();
    input.addEventListener('input', update);
  });
}

/* ── 4. Like Button (AJAX) ────────────────────────────────── */
function initLikeButtons() {
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.btn-like');
    if (!btn) return;

    // Prevent double-click
    if (btn.classList.contains('loading')) return;

    const postId = btn.dataset.postId;
    const url    = btn.dataset.url;
    if (!postId || !url) return;

    btn.classList.add('loading');

    ajaxPost(url)
      .then(data => {
        // Update like count display
        const countEl = document.getElementById(`like-count-${postId}`);
        if (countEl) countEl.textContent = data.like_count;

        // Toggle button state
        if (data.liked) {
          btn.classList.add('liked');
          btn.innerHTML = '❤ Liked';
          btn.setAttribute('aria-pressed', 'true');
          btn.setAttribute('aria-label', 'Unlike post');
          btn.dataset.liked = 'true';
          // Pulse animation
          btn.classList.add('pulse');
          btn.addEventListener('animationend', () => btn.classList.remove('pulse'), { once: true });
        } else {
          btn.classList.remove('liked');
          btn.innerHTML = '♡ Like';
          btn.setAttribute('aria-pressed', 'false');
          btn.setAttribute('aria-label', 'Like post');
          btn.dataset.liked = 'false';
        }
      })
      .catch(err => {
        console.error('Like error:', err);
        showToast('Something went wrong. Please try again.', 'error');
      })
      .finally(() => {
        btn.classList.remove('loading');
      });
  });
}

/* ── 5. Follow Button (AJAX) ──────────────────────────────── */
function initFollowButtons() {
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('.follow-btn');
    if (!btn || btn.classList.contains('loading')) return;

    const username = btn.dataset.username;
    const url      = btn.dataset.url;
    if (!username || !url) return;

    btn.classList.add('loading');
    const prevText = btn.textContent;
    btn.textContent = '...';

    ajaxPost(url)
      .then(data => {
        if (data.error) {
          showToast(data.error, 'error');
          btn.textContent = prevText;
          return;
        }

        // Update follower count if displayed on the same page
        const followerCountEl = document.getElementById(`follower-count-${username}`);
        if (followerCountEl) followerCountEl.textContent = data.follower_count;

        if (data.is_following) {
          btn.textContent = '✓ Following';
          btn.classList.remove('btn-primary');
          btn.classList.add('btn-outline');
          btn.setAttribute('aria-pressed', 'true');
          btn.dataset.following = 'true';
        } else {
          btn.textContent = '+ Follow';
          btn.classList.remove('btn-outline');
          btn.classList.add('btn-primary');
          btn.setAttribute('aria-pressed', 'false');
          btn.dataset.following = 'false';
        }
      })
      .catch(err => {
        console.error('Follow error:', err);
        btn.textContent = prevText;
        showToast('Something went wrong. Please try again.', 'error');
      })
      .finally(() => {
        btn.classList.remove('loading');
      });
  });
}

/* ── 6. Delete Confirmation Dialogs ──────────────────────── */
function initDeleteConfirms() {
  document.addEventListener('submit', (e) => {
    const form = e.target;
    // Find any submit button with data-confirm
    const btn = form.querySelector('[data-confirm]');
    if (!btn) return;

    // If the submit was triggered by this button
    if (e.submitter === btn || form.querySelector('[data-confirm]:focus')) {
      const message = btn.dataset.confirm || 'Are you sure?';
      if (!confirm(message)) {
        e.preventDefault();
      }
    }
  });

  // Also handle standalone buttons with data-confirm that are type=submit
  document.addEventListener('click', (e) => {
    const btn = e.target.closest('[data-confirm]');
    if (!btn) return;

    // Only intercept if it hasn't already been handled by the form submit event
    if (btn.tagName === 'BUTTON' && btn.type === 'submit') {
      const message = btn.dataset.confirm || 'Are you sure?';
      if (!confirm(message)) {
        e.preventDefault();
        e.stopImmediatePropagation();
      }
    }
  });
}

/* ── 7. Post Options Menu (keyboard accessible) ────────────── */
function initPostMenus() {
  document.addEventListener('click', (e) => {
    // Close all open menus when clicking elsewhere
    const clickedMenu = e.target.closest('.post-actions-menu');
    document.querySelectorAll('.post-menu-dropdown').forEach(menu => {
      if (!clickedMenu || !clickedMenu.contains(menu)) {
        // handled by CSS :hover, so no JS state needed
      }
    });
  });
}

/* ── 8. Password Visibility Toggle ───────────────────────── */
function initPasswordToggles() {
  document.querySelectorAll('.password-toggle').forEach(btn => {
    btn.addEventListener('click', () => {
      const targetId = btn.dataset.target;
      const input = document.getElementById(targetId);
      if (!input) return;
      input.type = input.type === 'password' ? 'text' : 'password';
      const icon = btn.querySelector('.eye-icon');
      if (icon) icon.textContent = input.type === 'password' ? '👁' : '🙈';
    });
  });
}

/* ── 9. Image Preview (file inputs) ──────────────────────── */
function initImagePreviews() {
  // Generic handler for any file input with a sibling preview
  document.querySelectorAll('input[type="file"][accept^="image"]').forEach(input => {
    if (input.id === 'id_avatar' || input.id === 'id_image') {
      // These are handled inline in each template, skip
    }
  });
}

/* ── 10. Toast Notifications ─────────────────────────────── */
function showToast(message, type = 'info') {
  let container = document.querySelector('.messages-container');
  if (!container) {
    container = document.createElement('div');
    container.className = 'messages-container';
    container.setAttribute('role', 'alert');
    container.setAttribute('aria-live', 'polite');
    document.body.appendChild(container);
  }

  const toast = document.createElement('div');
  toast.className = `message message-${type}`;
  toast.setAttribute('data-message', '');
  toast.innerHTML = `
    <span class="message-text">${message}</span>
    <button class="message-close" aria-label="Dismiss">✕</button>
  `;

  toast.querySelector('.message-close').addEventListener('click', () => toast.remove());
  container.appendChild(toast);

  // Auto-dismiss
  setTimeout(() => {
    toast.style.transition = 'opacity 0.4s, transform 0.4s';
    toast.style.opacity = '0';
    toast.style.transform = 'translateX(100%)';
    setTimeout(() => toast.remove(), 400);
  }, 4000);
}

/* ── 11. Active Nav Link Highlighting ────────────────────── */
function initActiveNav() {
  const currentPath = window.location.pathname;
  document.querySelectorAll('.nav-link').forEach(link => {
    if (link.getAttribute('href') === currentPath) {
      link.classList.add('active');
    }
  });
}

/* ── 12. Smooth scroll to comments ────────────────────────── */
function initScrollToComments() {
  if (window.location.hash === '#comments') {
    const el = document.getElementById('comments');
    if (el) {
      setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'start' }), 300);
    }
  }
}

/* ── 13. Feed comment inline expand (UX enhancement) ─────── */
function initInlineComments() {
  // On feed, "Comment" button scrolls to post_detail page comments
  // This is handled by href anchor links — no extra JS needed
}

/* ── 14. Textarea auto-resize ─────────────────────────────── */
function initAutoResize() {
  document.querySelectorAll('textarea.form-input').forEach(textarea => {
    function resize() {
      textarea.style.height = 'auto';
      textarea.style.height = (textarea.scrollHeight + 2) + 'px';
    }
    textarea.addEventListener('input', resize);
    // Initial resize for pre-filled values
    resize();
  });
}

/* ── 15. Sticky Navbar shadow on scroll ───────────────────── */
function initNavbarScroll() {
  const navbar = document.getElementById('navbar');
  if (!navbar) return;

  let lastScroll = 0;
  window.addEventListener('scroll', () => {
    const current = window.scrollY;
    if (current > 10) {
      navbar.style.boxShadow = 'var(--shadow-md)';
    } else {
      navbar.style.boxShadow = 'var(--shadow-sm)';
    }
    lastScroll = current;
  }, { passive: true });
}

/* ── Init ─────────────────────────────────────────────────── */
document.addEventListener('DOMContentLoaded', () => {
  initMobileNav();
  initMessages();
  initCharCounters();
  initLikeButtons();
  initFollowButtons();
  initDeleteConfirms();
  initPostMenus();
  initPasswordToggles();
  initImagePreviews();
  initActiveNav();
  initScrollToComments();
  initInlineComments();
  initAutoResize();
  initNavbarScroll();
});
