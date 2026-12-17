/* Site behaviour: theme toggle, typed tagline, publication filter, copy button
   and the one achievement toast. No dependencies. The initial theme is set by
   an inline script in <head>, before first paint. */
(function () {
  'use strict';

  var root = document.documentElement;
  var reduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  function store(key, value) {
    try {
      if (value === undefined) return localStorage.getItem(key);
      localStorage.setItem(key, value);
    } catch (e) { return null; } // private mode
    return null;
  }

  function setTheme(theme, persist) {
    root.setAttribute('data-theme', theme);
    if (persist) store('theme', theme);
    var btn = document.querySelector('.theme-toggle');
    if (btn) btn.setAttribute('aria-pressed', String(theme === 'dark'));
    document.dispatchEvent(new CustomEvent('themechange', { detail: { theme: theme } }));
  }

  function initTheme() {
    var btn = document.querySelector('.theme-toggle');
    if (btn) {
      btn.setAttribute('aria-pressed', String(root.getAttribute('data-theme') === 'dark'));
      btn.addEventListener('click', function () {
        setTheme(root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark', true);
      });
    }
    // Follow the system setting until the visitor makes a choice.
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    if (mq.addEventListener) {
      mq.addEventListener('change', function (e) {
        if (!store('theme')) setTheme(e.matches ? 'dark' : 'light', false);
      });
    }
  }

  /* Types the tagline out once. The full text stays in the accessible name. */
  function initTyped() {
    var el = document.querySelector('[data-type]');
    if (!el) return;
    var text = el.getAttribute('data-type');
    if (reduced) { el.classList.add('done'); return; }
    // An invisible copy holds the final size, so nothing below shifts while typing.
    el.setAttribute('aria-label', text);
    el.innerHTML = '<span class="ghost" aria-hidden="true"></span><span class="ink" aria-hidden="true"></span>';
    el.firstChild.textContent = text;
    var ink = el.lastChild, i = 0;
    (function tick() {
      ink.textContent = text.slice(0, ++i);
      if (i < text.length) setTimeout(tick, 12 + Math.random() * 18);
      else el.classList.add('done');
    }());
  }

  /* Publication filter: all / first-author. */
  function initFilters() {
    var bar = document.querySelector('[data-filters]');
    if (!bar) return;
    var items = document.querySelectorAll('[data-lead]');
    bar.addEventListener('click', function (e) {
      var btn = e.target.closest('button');
      if (!btn) return;
      Array.prototype.forEach.call(bar.querySelectorAll('button'), function (b) {
        b.setAttribute('aria-pressed', String(b === btn));
      });
      var leadOnly = btn.getAttribute('data-filter') === 'lead';
      Array.prototype.forEach.call(items, function (li) {
        li.hidden = leadOnly && li.getAttribute('data-lead') !== 'true';
      });
    });
  }

  function initCopy() {
    Array.prototype.forEach.call(document.querySelectorAll('[data-copy]'), function (btn) {
      btn.addEventListener('click', function () {
        if (!navigator.clipboard) return;
        navigator.clipboard.writeText(btn.getAttribute('data-copy')).then(function () {
          var label = btn.textContent;
          btn.textContent = 'Copied';
          setTimeout(function () { btn.textContent = label; }, 1400);
        });
      });
    });
  }

  /* A single, once-only achievement for zooming into the stacked spectrum. */
  function achievement(key, title, body) {
    if (store('ach-' + key)) return;
    store('ach-' + key, '1');
    var t = document.createElement('div');
    t.className = 'toast';
    t.setAttribute('role', 'status');
    t.innerHTML = '<img src="/assets/img/pixel/galaxy.svg" alt=""><div><b></b><span></span></div>';
    t.querySelector('b').textContent = title;
    t.querySelector('span').textContent = body;
    document.body.appendChild(t);
    requestAnimationFrame(function () { requestAnimationFrame(function () { t.classList.add('show'); }); });
    setTimeout(function () { t.classList.remove('show'); setTimeout(function () { t.remove(); }, 500); }, 4200);
  }

  document.addEventListener('DOMContentLoaded', function () {
    initTheme();
    initTyped();
    initFilters();
    initCopy();
    document.addEventListener('spectrumzoom', function () {
      achievement('zoom', 'Achievement unlocked: Spectroscopist',
                  'You zoomed into 135 galaxies from the first billion years.');
    });
  });
}());
