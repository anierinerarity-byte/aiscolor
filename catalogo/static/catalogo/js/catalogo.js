(function () {
  var token = (document.querySelector('meta[name="csrf-token"]') || {}).content;
  var toastEl = document.getElementById('toast'), toastTimer;
  window.aisToast = function (msg) {
    if (!toastEl) return;
    toastEl.textContent = msg; toastEl.classList.add('show');
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 1800);
  };
  function setBadge(n) {
    var b = document.getElementById('badge'); if (!b) return;
    b.textContent = n; b.hidden = !n;
  }
  document.addEventListener('click', function (e) {
    var btn = e.target.closest('[data-toggle-sel]');
    if (!btn) return;
    e.preventDefault();
    fetch(btn.dataset.toggleSel, {
      method: 'POST', credentials: 'same-origin',
      headers: { 'X-CSRFToken': token, 'X-Requested-With': 'XMLHttpRequest' }
    }).then(function (r) { return r.json(); }).then(function (d) {
      btn.classList.toggle('is-selected', d.seleccionado);
      btn.setAttribute('aria-pressed', d.seleccionado);
      var t = btn.querySelector('.sel-text');
      if (t && btn.dataset.textOn) t.textContent = d.seleccionado ? btn.dataset.textOn : btn.dataset.textOff;
      setBadge(d.total);
      aisToast(d.seleccionado ? d.codigo + ' agregado a tu selección' : d.codigo + ' quitado');
      if (!d.seleccionado && btn.closest('.sel-grid')) location.reload();
    }).catch(function () { aisToast('No se pudo guardar. Intenta de nuevo.'); });
  });
  var copiar = document.getElementById('copiar');
  if (copiar) copiar.addEventListener('click', function () {
    var ta = document.getElementById('lista-texto'); ta.select(); ta.setSelectionRange(0, 99999);
    var ok = false;
    try { ok = document.execCommand('copy'); } catch (_) {}
    aisToast(ok ? 'Lista copiada' : 'Mantén presionado el texto para copiarlo');
  });
})();
