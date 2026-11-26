'use strict';

const pl = document.documentElement.lang === 'pl';
const copy = {
  add: pl ? '+ Dodaj do zapytania' : '+ Add to enquiry',
  added: pl ? '✓ W zapytaniu' : '✓ In your enquiry',
  remove: pl ? 'Usuń' : 'Remove',
  removed: pl ? 'Usunięto z zapytania' : 'Removed from enquiry',
  empty: pl ? 'Dodaj co najmniej jeden produkt.' : 'Add at least one product.',
  results: pl ? 'Liczba produktów' : 'Products',
  sending: pl ? 'Wysyłanie wiadomości…' : 'Sending your message…',
  sent: pl ? 'Wiadomość została wysłana.' : 'Your message was sent.',
  offline: pl ? 'Formularz wysyła wiadomości po uruchomieniu strony na serwerze z PHP.' : 'The form can send messages when hosted on a PHP server.',
  error: pl ? 'Nie udało się wysłać wiadomości. Spróbuj ponownie.' : 'The message could not be sent. Please try again.',
};
const storageKey = 'forme.enquiry.v1';
const live = document.querySelector('[data-live]');
const counts = document.querySelectorAll('[data-count]');
const buttons = document.querySelectorAll('[data-add]');
const list = document.querySelector('[data-selection]');
const listProducts = list ? JSON.parse(list.dataset.products) : {};
const form = document.querySelector('[data-form]');
const menuToggle = document.querySelector('.menu-toggle');
const navigation = document.getElementById('main-nav');

if (menuToggle && navigation) {
  const headerRight = menuToggle.closest('.header-right');
  const mobile = window.matchMedia('(max-width: 720px)');

  function setMenu(open) {
    menuToggle.setAttribute('aria-expanded', String(open));
    headerRight.classList.toggle('menu-open', open);
  }

  menuToggle.hidden = false;
  headerRight.classList.add('has-mobile-menu');
  menuToggle.addEventListener('click', () => {
    const open = menuToggle.getAttribute('aria-expanded') === 'false';
    setMenu(open);
    if (open) navigation.querySelector('a')?.focus();
  });
  document.addEventListener('click', event => {
    if (!headerRight.contains(event.target)) setMenu(false);
  });
  headerRight.addEventListener('keydown', event => {
    if (event.key !== 'Escape' || !headerRight.classList.contains('menu-open')) return;
    setMenu(false);
    menuToggle.focus();
  });
  mobile.addEventListener('change', () => setMenu(false));
}

function loadSelection(value) {
  const items = JSON.parse(value || '[]');
  return new Set(Array.isArray(items) ? items.filter(item => typeof item === 'string') : []);
}

let selection = new Set();
try {
  selection = loadSelection(localStorage.getItem(storageKey));
} catch {
  // Keep the current page usable in browsers that block storage.
}

function paintSelection() {
  counts.forEach(count => { count.textContent = selection.size; });
  buttons.forEach(button => {
    const active = selection.has(button.dataset.add);
    button.setAttribute('aria-pressed', String(active));
    button.textContent = active ? copy.added : copy.add;
  });
  if (!list) return;
  list.replaceChildren();
  for (const slug of selection) {
    const product = Object.hasOwn(listProducts, slug) ? listProducts[slug] : null;
    if (!product) continue;
    const item = document.createElement('li');
    const description = document.createElement('div');
    const link = document.createElement('a');
    link.href = product.url;
    link.textContent = product.name;
    const fit = document.createElement('small');
    fit.textContent = product.fit;
    description.append(link, fit);
    const remove = document.createElement('button');
    remove.type = 'button';
    remove.className = 'button secondary';
    remove.textContent = copy.remove;
    remove.setAttribute('aria-label', copy.remove + ' ' + product.name);
    remove.addEventListener('click', () => {
      updateSelection(slug, product.name);
      const next = list.querySelector('button') || list.parentElement.querySelector('.button');
      next?.focus();
    });
    item.append(description, remove);
    list.append(item);
  }
  document.querySelector('[data-empty]').hidden = list.childElementCount > 0;
}

function saveSelection() {
  try {
    localStorage.setItem(storageKey, JSON.stringify([...selection]));
  } catch {
    // Selection is still available for this page.
  }
  paintSelection();
}

function updateSelection(slug, name) {
  const removed = selection.delete(slug);
  if (!removed) selection.add(slug);
  saveSelection();
  live.textContent = name + ' · ' + (removed ? copy.removed : copy.added);
}

buttons.forEach(button => {
  button.addEventListener('click', () => updateSelection(button.dataset.add, button.dataset.name));
});
window.addEventListener('storage', event => {
  if (event.key !== storageKey) return;
  try {
    selection = loadSelection(event.newValue);
    paintSelection();
  } catch {
    // Ignore invalid data from older versions.
  }
});
paintSelection();

const filters = document.querySelector('[data-filters]');
if (filters) {
  const cards = [...document.querySelectorAll('[data-item]')];
  const query = filters.querySelector('[data-search]');
  const category = filters.querySelector('[data-category-filter]');
  const brand = filters.querySelector('[data-brand-filter]');
  const noResults = document.querySelector('[data-no-results]');
  const results = document.querySelector('[data-results]');
  const normalize = text => text.toLowerCase().normalize('NFD').replace(/\p{Diacritic}/gu, '').replaceAll('ł', 'l').trim();
  const params = new URLSearchParams(window.location.search);
  if ([...category.options].some(option => option.value === params.get('category'))) {
    category.value = params.get('category');
  }

  function filterCatalog() {
    const words = normalize(query.value).split(/\s+/);
    let count = 0;
    for (const card of cards) {
      const searchable = normalize(card.querySelector('h3').textContent + ' ' + card.querySelector('.model').textContent + ' ' + card.dataset.brand);
      const matches = (!category.value || card.dataset.category === category.value)
        && (!brand.value || card.dataset.brand === brand.value)
        && words.every(word => searchable.includes(word));
      card.hidden = !matches;
      if (matches) count += 1;
    }
    results.textContent = copy.results + ': ' + count;
    noResults.hidden = count > 0;
  }

  filters.hidden = false;
  filters.addEventListener('input', filterCatalog);
  filters.addEventListener('change', filterCatalog);
  filterCatalog();
}

const largePhoto = document.querySelector('[data-large-photo]');
if (largePhoto) {
  const thumbnails = [...document.querySelectorAll('[data-photo]')];
  thumbnails.forEach(thumbnail => {
    thumbnail.addEventListener('click', event => {
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      event.preventDefault();
      largePhoto.href = thumbnail.href;
      largePhoto.querySelector('img').src = thumbnail.href;
      thumbnails.forEach(item => item.removeAttribute('aria-current'));
      thumbnail.setAttribute('aria-current', 'true');
      live.textContent = thumbnail.getAttribute('aria-label');
    });
  });
}

if (form) {
  const status = form.querySelector('[data-status]');
  const submit = form.querySelector('button[type=submit]');
  const isEnquiry = form.elements.kind.value === 'enquiry';

  function showStatus(message, error = false) {
    status.textContent = message;
    status.dataset.error = String(error);
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (window.location.protocol === 'file:') {
      showStatus(copy.offline, true);
      return;
    }
    const data = new FormData(form);
    const sentProducts = isEnquiry ? [...selection].filter(slug => Object.hasOwn(listProducts, slug)) : [];
    if (isEnquiry && sentProducts.length === 0) {
      showStatus(copy.empty, true);
      return;
    }
    data.set('products', JSON.stringify(sentProducts));
    submit.disabled = true;
    showStatus(copy.sending);
    try {
      const response = await fetch(form.action, { method: 'POST', body: data, headers: { Accept: 'application/json' } });
      const result = await response.json();
      if (!response.ok || result.ok !== true) {
        showStatus(result.message || copy.error, true);
        return;
      }
      form.reset();
      if (isEnquiry) {
        sentProducts.forEach(slug => selection.delete(slug));
        saveSelection();
      }
      showStatus(copy.sent);
    } catch {
      showStatus(copy.error, true);
    } finally {
      submit.disabled = false;
    }
  });
}
