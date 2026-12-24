(() => {
  const form = document.getElementById('contactForm');
  const button = document.getElementById('submitButton');
  const status = document.getElementById('formStatus');
  const names = ['name', 'phone', 'email', 'company', 'message'];
  const field = (name) => form.elements.namedItem(name);
  const value = (name) => field(name).value.trim();

  const DIRECT_CONTACT = 'Llamanos al 0342 455-0276 o escribinos a info@taponesfos.com.ar.';

  const setError = (name, message) => {
    const error = document.getElementById(`${name}Error`);
    error.textContent = message || '';
    error.hidden = !message;
    field(name).setAttribute('aria-invalid', String(Boolean(message)));
  };

  const validate = () => {
    const errors = {};
    if (!value('name')) errors.name = 'Ingresá tu nombre.';
    if (!value('message')) errors.message = 'Contanos qué necesitás.';
    if (!value('phone') && !value('email')) {
      errors.phone = 'Dejanos un teléfono o un correo para responderte.';
    }
    if (value('phone') && !/^[0-9+()\-/. ]{6,30}$/.test(value('phone'))) {
      errors.phone = 'Revisá el teléfono: usá solo números.';
    }
    if (value('email') && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value('email'))) {
      errors.email = 'Revisá el correo: parece incompleto.';
    }
    return errors;
  };

  const showErrors = (errors) => {
    names.forEach((name) => setError(name, errors[name]));
    const first = names.find((name) => errors[name]);
    if (first) field(first).focus();
    return Boolean(first);
  };

  const showStatus = (message, isError) => {
    status.textContent = message;
    status.classList.toggle('is-error', isError);
    status.hidden = false;
  };

  // Llega completo desde "Cotizar" en el catálogo
  const product = new URLSearchParams(window.location.search).get('producto');
  if (product) field('message').value = `Quiero cotizar: ${product.slice(0, 300)}\nCantidad: `;

  // Al corregir un campo se quita su aviso; nunca se marca antes de enviar
  names.forEach((name) => field(name).addEventListener('input', () => {
    setError(name, '');
    if (name === 'email') setError('phone', '');
  }));

  form.addEventListener('submit', async (event) => {
    event.preventDefault();
    status.hidden = true;
    if (showErrors(validate())) return;

    const { apiBaseUrl } = window.FOS_CONFIG;
    if (!apiBaseUrl) {
      showStatus(`El formulario no está disponible por ahora. ${DIRECT_CONTACT}`, true);
      return;
    }

    button.disabled = true;
    button.textContent = 'Enviando...';
    try {
      const response = await fetch(`${apiBaseUrl}/api/contact`, {
        method: 'POST',
        headers: { Accept: 'application/json', 'Content-Type': 'application/json' },
        body: JSON.stringify(Object.fromEntries(new FormData(form))),
      });
      const result = await response.json().catch(() => ({}));

      if (response.ok) {
        form.reset();
        showStatus('Recibimos tu consulta. Te vamos a responder por el medio que nos dejaste.', false);
        status.focus();
      } else if (response.status !== 422 || !showErrors(result.errors || {})) {
        showStatus(`${result.message || 'No pudimos enviar el mensaje.'} ${DIRECT_CONTACT}`, true);
      }
    } catch (error) {
      showStatus(`No pudimos enviar el mensaje. ${DIRECT_CONTACT}`, true);
    } finally {
      button.disabled = false;
      button.textContent = 'Enviar consulta';
    }
  });
})();
