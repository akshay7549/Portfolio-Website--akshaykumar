const catalog = document.querySelector('[data-catalog-tools]');
if (catalog) {
  const buttons = [...catalog.querySelectorAll('[data-filter]')];
  const cards = [...document.querySelectorAll('[data-project-card]')];
  const search = catalog.querySelector('[data-search-input]');
  const results = document.querySelector('[data-results]');
  const empty = document.querySelector('[data-no-results]');
  let group = 'All';

  function filterProjects() {
    const words = search.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const card of cards) {
      const text = card.dataset.search.toLowerCase();
      const shown = (group === 'All' || group === card.dataset.group)
        && words.every(word => text.includes(word));
      card.hidden = !shown;
      if (shown) count++;
    }
    results.textContent = `${count} ${count === 1 ? 'project' : 'projects'}`;
    empty.hidden = count !== 0;
  }

  for (const button of buttons) {
    button.addEventListener('click', () => {
      group = button.dataset.filter;
      for (const option of buttons) {
        option.setAttribute('aria-pressed', String(option === button));
      }
      filterProjects();
    });
  }
  search.addEventListener('input', filterProjects);
  catalog.hidden = false;
}

const dialog = document.querySelector('[data-gallery-dialog]');
if (dialog && typeof dialog.showModal === 'function') {
  const photographs = [...document.querySelectorAll('[data-gallery-image]')];
  const picture = dialog.querySelector('img');
  const caption = dialog.querySelector('[data-gallery-caption]');
  const previous = dialog.querySelector('[data-gallery-prev]');
  const next = dialog.querySelector('[data-gallery-next]');
  const close = dialog.querySelector('[data-gallery-close]');
  let original;
  let current = 0;

  function showPhoto(position) {
    if (position < 0 || position >= photographs.length) return;
    current = position;
    const item = photographs[position];
    picture.src = item.href;
    picture.alt = item.querySelector('img').alt;
    caption.textContent = `${position + 1} of ${photographs.length} · ${item.dataset.caption}`;
    previous.disabled = position === 0;
    next.disabled = position === photographs.length - 1;
  }

  photographs.forEach((item, index) => item.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    original = item;
    showPhoto(index);
    dialog.showModal();
    close.focus();
  }));
  previous.addEventListener('click', () => showPhoto(current - 1));
  next.addEventListener('click', () => showPhoto(current + 1));
  close.addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => original?.focus());
  dialog.addEventListener('keydown', event => {
    if (event.key === 'ArrowLeft') showPhoto(current - 1);
    if (event.key === 'ArrowRight') showPhoto(current + 1);
  });
}
