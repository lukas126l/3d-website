'use strict';

(() => {
  const key = 'forme.theme';
  const root = document.documentElement;
  const localPreview = location.protocol === 'file:';
  const previewTheme = localPreview ? new URLSearchParams(location.search).get('theme') : null;

  function storedTheme() {
    try {
      return localStorage.getItem(key);
    } catch {
      return null;
    }
  }

  function apply(theme) {
    root.dataset.theme = theme === 'light' ? 'light' : 'dark';
    document.querySelector('meta[name="theme-color"]').content =
      root.dataset.theme === 'light' ? '#f7f8f5' : '#101821';
  }

  apply(previewTheme ?? storedTheme());

  document.addEventListener('DOMContentLoaded', () => {
    const toggle = document.querySelector('[data-theme-toggle]');
    const icon = toggle.querySelector('[data-theme-icon]');
    const polish = root.lang === 'pl';

    function updateControl() {
      const light = root.dataset.theme === 'light';
      toggle.setAttribute('aria-pressed', String(light));
      toggle.title = light
        ? (polish ? 'Przełącz na ciemny motyw' : 'Switch to dark theme')
        : (polish ? 'Przełącz na jasny motyw' : 'Switch to light theme');
      icon.textContent = light ? '☾' : '☼';
    }

    toggle.hidden = false;
    updateControl();
    toggle.addEventListener('click', () => {
      const theme = root.dataset.theme === 'light' ? 'dark' : 'light';
      apply(theme);
      updateControl();
      try {
        localStorage.setItem(key, theme);
      } catch {
        // The switch still works when the viewer blocks storage.
      }
    });
    window.addEventListener('storage', event => {
      if (event.key !== key) return;
      apply(event.newValue);
      updateControl();
    });

    if (localPreview) {
      // Some browsers give each local HTML file its own storage.
      document.addEventListener('click', event => {
        const link = event.target.closest('a[href]');
        if (!link || link.getAttribute('href').startsWith('#')) return;
        const target = new URL(link.href);
        if (target.protocol !== 'file:' || !target.pathname.endsWith('/index.html')) return;
        target.searchParams.set('theme', root.dataset.theme);
        link.href = target.href;
      });
    }
  });
})();
