// El fragmento nunca viaja en la petición HTTP ni en los logs de Cloud Run.
(() => {
 const parameters = new URLSearchParams(location.hash.slice(1));
 const access = parameters.get('access');
 const destination = location.pathname === '/slides.html' ? '/slides.html#slide-1'
  : location.pathname === '/reto.html' ? '/reto.html#pregunta-1'
  : location.pathname === '/recorrido.html' ? '/recorrido.html#modelo'
  : location.pathname === '/metodologia.html' ? '/metodologia.html' : '/#pregunta-1';
 if (access) {
  history.replaceState(null, '', destination);
  const message = document.getElementById('access-message');
  if (message) message.textContent = 'Abriendo la demostración…';
  fetch('/auth/session', {
    method: 'POST',
    credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ token: access }),
  }).then(response => {
    if (!response.ok) throw new Error('El enlace no es válido o ya venció. Pide al equipo un enlace nuevo.');
    location.replace(destination);
  }).catch(error => {
    const explanation = error.message || 'No pudimos abrir la demostración. Inténtalo de nuevo.';
    if (message) message.textContent = explanation;
    else document.body.textContent = explanation;
  });
 }
})();
