(() => {
  const form = document.getElementById('catalogFilters');
  const { q, marca, tipo } = form.elements;
  const count = document.getElementById('resultCount');
  const empty = document.getElementById('emptyState');
  const emptyLink = document.getElementById('emptyLink');
  const table = document.querySelector('.catalog-table');

  // Ignora acentos y mayúsculas, y trata igual "38,1" y "38.1"
  const normalize = (text) => text
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '')
    .toLowerCase()
    .replace(/,/g, '.');

  const items = [...document.querySelectorAll('#catalogRows tr')].map((row) => {
    const cells = [...row.cells].slice(0, 5).map((cell) => cell.textContent);
    const text = normalize([...cells, row.dataset.marcas].join(' '));
    // La versión compacta permite encontrar "F-100" o "6-354" escritos como "f100" o "6354"
    return { row, text: `${text} ${text.replace(/-/g, '')}`, brands: row.dataset.marcas.split('|') };
  });

  const apply = () => {
    const words = normalize(q.value).split(/\s+/).filter(Boolean);
    let visible = 0;

    items.forEach(({ row, text, brands }) => {
      const matches = words.every((word) => text.includes(word))
        && (!marca.value || brands.includes(marca.value))
        && (!tipo.value || row.dataset.tipo === tipo.value);
      row.hidden = !matches;
      if (matches) visible += 1;
    });

    count.textContent = visible === 1 ? '1 artículo' : `${visible} artículos`;
    table.hidden = visible === 0;
    empty.hidden = visible !== 0;

    const wanted = [marca.value, q.value.trim()].filter(Boolean).join(' ');
    emptyLink.href = wanted ? `contacto.html?producto=${encodeURIComponent(wanted)}` : 'contacto.html';

    const params = new URLSearchParams();
    if (q.value.trim()) params.set('q', q.value.trim());
    if (marca.value) params.set('marca', marca.value);
    if (tipo.value) params.set('tipo', tipo.value);
    const query = params.toString();
    window.history.replaceState(null, '', query ? `?${query}` : window.location.pathname);
  };

  const selectIfValid = (select, value) => {
    if ([...select.options].some((option) => option.value === value)) select.value = value;
  };

  const initial = new URLSearchParams(window.location.search);
  q.value = initial.get('q') || '';
  selectIfValid(marca, initial.get('marca') || '');
  selectIfValid(tipo, initial.get('tipo') || '');

  form.addEventListener('input', apply);
  form.addEventListener('submit', (event) => {
    event.preventDefault();
    q.blur();
  });
  document.getElementById('clearFilters').addEventListener('click', () => {
    form.reset();
    apply();
    q.focus();
  });

  apply();
})();
