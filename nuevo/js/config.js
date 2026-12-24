// Datos que cambian según el entorno. Es el único archivo a revisar al publicar.
(() => {
  // Desarrollo: esta computadora o la red local (para probar desde el celular)
  const { hostname } = window.location;
  const isDevelopment = hostname === 'localhost'
    || /^(127|10|192\.168|172\.(1[6-9]|2\d|3[01]))\.[\d.]+$/.test(hostname);

  window.FOS_CONFIG = {
    // PENDIENTE: completar la URL de producción del backend, sin barra final.
    // Mientras esté vacía, en producción el formulario ofrece teléfono y correo.
    apiBaseUrl: isDevelopment ? `http://${hostname}:8080/symfony_backend/public` : '',

    // PENDIENTE: número con código de país y área, solo dígitos (ej.: 5493425550100).
    // Mientras esté vacío, los accesos a WhatsApp no se muestran.
    whatsapp: '',
  };
})();
