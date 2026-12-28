'use strict';

const toggle = document.querySelector('.menu-toggle');
const navigation = document.querySelector('#primary-nav');
const narrow = window.matchMedia('(max-width: 980px)');
const home = document.body.classList.contains('home');

function setMenu(open) {
  navigation.classList.toggle('open', open);
  toggle.setAttribute('aria-expanded', String(open));
}

if (toggle && navigation && !home) {
  document.documentElement.classList.add('enhanced');
  toggle.hidden = false;
  toggle.addEventListener('click', () => setMenu(toggle.getAttribute('aria-expanded') === 'false'));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      setMenu(false);
      toggle.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.masthead')) setMenu(false);
  });
  narrow.addEventListener('change', () => {
    const restore = narrow.matches && navigation.contains(document.activeElement);
    setMenu(false);
    if (restore) toggle.focus();
  });
}

if (location.hostname === 'shaficse.github.io') {
  const destination = new URL(location.href);
  destination.hostname = 'shafidoula.github.io';
  if (destination.pathname === '/index.html') destination.pathname = '/';
  location.replace(destination.href);
} else if (home) {
  // Preserve bookmarks to sections that moved off the landing page.
  const formerSections = new Map([
    ['vision', 'research'], ['interests', 'research#interests'],
    ['collaborations', 'research#collaborations'], ['news', 'research#news'],
    ['publications', 'publications'], ['projects', 'projects'],
    ['experience', 'experience#employment'], ['education', 'experience#education'],
    ['skills', 'experience#skills'], ['talks', 'teaching#talks'],
  ]);
  function followFormerSection() {
    const target = formerSections.get(location.hash.slice(1));
    if (!target) return;
    const [section, fragment] = target.split('#');
    const suffix = document.documentElement.lang === 'ja' ? '-ja.html' : '.html';
    const destination = new URL(section + suffix, window.location.href);
    destination.hash = fragment || '';
    location.replace(destination);
  }
  window.addEventListener('hashchange', followFormerSection);
  followFormerSection();
}

const languageLink = document.querySelector('.lang-link');
function syncLanguageLink() {
  if (languageLink) languageLink.hash = window.location.hash;
}
window.addEventListener('hashchange', syncLanguageLink);
syncLanguageLink();

const form = document.querySelector('[data-filters]');
if (form) {
  const entries = Array.from(document.querySelectorAll('[data-entry]'));
  const groups = document.querySelectorAll('[data-group]');
  const count = form.querySelector('output');
  const empty = document.querySelector('[data-empty]');
  function filter() {
    const query = new FormData(form);
    const words = String(query.get('q') || '').trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let matches = 0;
    for (const entry of entries) {
      const text = [entry.textContent, entry.dataset.domain, entry.dataset.type].join(' ').toLocaleLowerCase();
      const matchesFields = Array.from(form.querySelectorAll('select')).every(select =>
        !select.value || entry.dataset[select.name] === select.value);
      entry.hidden = !(matchesFields && words.every(word => text.includes(word)));
      if (!entry.hidden) matches += 1;
    }
    for (const group of groups) group.hidden = !group.querySelector('[data-entry]:not([hidden])');
    count.value = count.dataset.label + ' · ' + matches + ' / ' + entries.length;
    empty.hidden = matches !== 0;
  }
  form.hidden = false;
  form.addEventListener('input', filter);
  form.addEventListener('change', filter);
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('reset', () => requestAnimationFrame(filter));
  filter();
}
