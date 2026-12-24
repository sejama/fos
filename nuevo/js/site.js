(() => {
  // Menú en pantallas chicas
  const toggle = document.querySelector('.menu-toggle');
  const navLinks = document.getElementById('siteNav');

  if (toggle && navLinks) {
    const setOpen = (isOpen) => {
      navLinks.classList.toggle('is-open', isOpen);
      toggle.setAttribute('aria-expanded', String(isOpen));
      toggle.setAttribute('aria-label', isOpen ? 'Cerrar menú' : 'Abrir menú');
    };

    toggle.addEventListener('click', () => setOpen(toggle.getAttribute('aria-expanded') !== 'true'));
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setOpen(false);
        toggle.focus();
      }
    });
  }

  // Accesos a WhatsApp: aparecen solo si hay un número configurado
  const { whatsapp } = window.FOS_CONFIG;
  if (whatsapp) {
    const text = encodeURIComponent('Hola, quiero pedir una cotización de tapones FOS.');
    document.querySelectorAll('[data-whatsapp]').forEach((link) => {
      link.href = `https://wa.me/${whatsapp}?text=${text}`;
      link.hidden = false;
    });
    document.querySelectorAll('[data-whatsapp-row]').forEach((row) => { row.hidden = false; });
  }
})();
