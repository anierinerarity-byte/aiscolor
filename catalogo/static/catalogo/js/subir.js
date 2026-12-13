(function () {
  var input = document.getElementById('archivos'), drop = document.getElementById('drop'),
      filas = document.getElementById('filas'), form = document.getElementById('form-subir'),
      enviar = document.getElementById('enviar'), cuenta = document.getElementById('cuenta'),
      prog = document.getElementById('progreso'), barra = document.getElementById('barra'),
      res = document.getElementById('resultado');
  var items = []; // {file, url, titulo, desc}

  function sync() {
    var dt = new DataTransfer();
    items.forEach(function (it) { dt.items.add(it.file); });
    input.files = dt.files;
    cuenta.textContent = items.length;
    enviar.disabled = !items.length;
  }
  function render() {
    filas.innerHTML = '';
    items.forEach(function (it, i) {
      var row = document.createElement('div'); row.className = 'fila';
      row.innerHTML = '<img alt=""><div class="campos">' +
        '<label>Título<input type="text" name="titulo" maxlength="120"></label>' +
        '<label>Descripción<textarea class="in" name="descripcion" rows="2"></textarea></label></div>' +
        '<button type="button" class="quitar" aria-label="Quitar">×</button>';
      row.querySelector('img').src = it.url;
      var t = row.querySelector('input'), d = row.querySelector('textarea');
      t.value = it.titulo; d.value = it.desc;
      t.placeholder = it.file.name;
      t.addEventListener('input', function () { it.titulo = t.value; });
      d.addEventListener('input', function () { it.desc = d.value; });
      row.querySelector('.quitar').addEventListener('click', function () {
        URL.revokeObjectURL(it.url); items.splice(i, 1); sync(); render();
      });
      filas.appendChild(row);
    });
  }
  function agregar(files) {
    Array.prototype.forEach.call(files, function (f) {
      if (!/^image\//.test(f.type)) return;
      items.push({ file: f, url: URL.createObjectURL(f), titulo: '', desc: '' });
    });
    sync(); render();
  }
  input.addEventListener('change', function () {
    // el input reemplaza su lista: reconstruimos con lo nuevo + lo anterior
    var nuevos = Array.prototype.slice.call(input.files);
    var previos = items.map(function (i) { return i.file; });
    var soloNuevos = nuevos.filter(function (f) { return previos.indexOf(f) === -1; });
    agregar(soloNuevos);
  });
  ['dragenter', 'dragover'].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.add('over'); });
  });
  ['dragleave', 'drop'].forEach(function (ev) {
    drop.addEventListener(ev, function (e) { e.preventDefault(); drop.classList.remove('over'); });
  });
  drop.addEventListener('drop', function (e) { agregar(e.dataTransfer.files); });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!items.length) return;
    var xhr = new XMLHttpRequest();
    xhr.open('POST', form.action);
    xhr.setRequestHeader('X-Requested-With', 'XMLHttpRequest');
    xhr.upload.onprogress = function (ev) { if (ev.lengthComputable) barra.style.width = (ev.loaded / ev.total * 100) + '%'; };
    prog.hidden = false; barra.style.width = '0'; res.hidden = true; enviar.disabled = true;
    xhr.onload = function () {
      var data = {}; try { data = JSON.parse(xhr.responseText); } catch (_) {}
      prog.hidden = true; res.hidden = false;
      if (xhr.status === 200 && data.ok !== undefined) {
        res.className = 'msg ' + (data.errores.length ? 'msg-warning' : 'msg-success');
        res.textContent = 'Se subieron ' + data.ok + ' diseño(s).' + (data.errores.length ? ' Con problemas: ' + data.errores.join(' | ') : '');
        items.forEach(function (it) { URL.revokeObjectURL(it.url); });
        items = []; sync(); render();
      } else {
        res.className = 'msg msg-error';
        res.textContent = 'No se pudo subir (código ' + xhr.status + '). Revisa tu sesión de administrador e inténtalo otra vez.';
        enviar.disabled = false;
      }
    };
    xhr.onerror = function () { prog.hidden = true; res.hidden = false; res.className = 'msg msg-error'; res.textContent = 'Error de red al subir.'; enviar.disabled = false; };
    xhr.send(new FormData(form));
  });
})();
