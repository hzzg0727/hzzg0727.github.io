// Explicit index filenames also let the whole site work from disk.
if (location.protocol.startsWith('http')) {
  for (const a of document.querySelectorAll('a[href$="index.html"]')) {
    a.href = a.href.slice(0, -'index.html'.length);
  }
}

const tools = document.querySelector('.tools');
if (tools) {
  const input = tools.querySelector('input');
  const select = tools.querySelector('select');
  const empty = document.querySelector('#empty');
  const sections = [...document.querySelectorAll('.year')];
  const simplify = s => s.normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase()
    .replace(/[^a-z0-9]+/g, ' ').trim();
  const records = [...document.querySelectorAll('[data-topic]')].map(item => ({
    item, text: simplify(item.textContent + ' ' + item.dataset.doi)
  }));
  function filter() {
    const words = simplify(input.value).split(' ');
    let count = 0;
    for (const {item, text} of records) {
      item.hidden = (select.value && item.dataset.topic !== select.value) ||
        !words.every(word => text.includes(word));
      if (!item.hidden) count++;
    }
    for (const section of sections) {
      section.hidden = !section.querySelector('article:not([hidden])');
    }
    empty.hidden = count !== 0;
    document.querySelector('#matches').textContent =
      count + (count === 1 ? ' publication' : ' publications');
  }
  tools.hidden = false;
  input.addEventListener('input', filter);
  select.addEventListener('change', filter);
  empty.querySelector('button').addEventListener('click', () => {
    input.value = select.value = '';
    filter();
    input.focus();
  });
  window.addEventListener('pageshow', filter);
}
