/**
 * Poglavlje 3 — Ollama frontend
 * Chat, usporedba modela, SSE streaming
 */
var historija = [];
var defaultModel = 'llama3.2:1b';

function escapeHtml(t) {
  var d = document.createElement('div');
  d.textContent = t;
  return d.innerHTML;
}

function renderChat() {
  var box = document.getElementById('chat-messages');
  var html = '';
  for (var i = 0; i < historija.length; i++) {
    var m = historija[i];
    html += '<div class="msg ' + m.role + '">' +
      '<div class="msg-role">' + m.role + '</div>' +
      '<div>' + escapeHtml(m.content) + '</div></div>';
  }
  box.innerHTML = html;
  box.scrollTop = box.scrollHeight;
}

async function ucitajStatus() {
  try {
    var r = await fetch('/api/status');
    var data = await r.json();
    var elOllama = document.getElementById('st-ollama');
    elOllama.textContent = data.ollama_dostupan ? 'Online' : 'Offline';
    elOllama.className = 'status-value ' + (data.ollama_dostupan ? 'status-ok' : 'status-warn');
    document.getElementById('st-ram').textContent = data.ram_slobodno_gb + ' GB';
    document.getElementById('st-model').textContent = data.preporuceni_model;
    defaultModel = data.preporuceni_model;
    var modelsEl = document.getElementById('st-models');
    modelsEl.textContent = data.ucitani_modeli.length
      ? 'Učitani modeli: ' + data.ucitani_modeli.join(', ')
      : 'Nema preuzetih modela — pokrenite: docker exec ai-trening-ollama ollama pull llama3.2:1b';

    var sel = document.getElementById('chat-model');
    sel.innerHTML = '';
    var opts = data.ucitani_modeli.length ? data.ucitani_modeli : [data.preporuceni_model];
    opts.forEach(function (m) {
      var o = document.createElement('option');
      o.value = m;
      o.textContent = m;
      sel.appendChild(o);
    });
  } catch (e) {
    console.error(e);
  }
}

async function posaljiPoruku() {
  var input = document.getElementById('chat-input');
  var tekst = input.value.trim();
  if (!tekst) return;

  historija.push({ role: 'user', content: tekst });
  input.value = '';
  renderChat();

  var model = document.getElementById('chat-model').value || defaultModel;

  try {
    var response = await fetch('/api/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ poruke: historija, model: model, temperature: 0.7 })
    });
    if (!response.ok) {
      var err = await response.json();
      throw new Error(err.detail || 'HTTP ' + response.status);
    }
    var data = await response.json();
    historija = data.poruke;
    renderChat();
    document.getElementById('chat-meta').textContent =
      'Model: ' + data.model + ' | Tokeni: in=' + data.tokeni_input + ' out=' + data.tokeni_output +
      ' | ' + data.trajanje_ms + ' ms | izvor=' + data.izvor;
  } catch (e) {
    alert('Greška: ' + e.message);
    historija.pop();
    renderChat();
  }
}

async function usporediModele() {
  var prompt = document.getElementById('compare-prompt').value.trim();
  if (!prompt) return;

  document.getElementById('cmp-deepseek').textContent = 'Učitavam...';
  document.getElementById('cmp-ollama').textContent = 'Učitavam...';

  var model = document.getElementById('chat-model').value || defaultModel;
  var response = await fetch('/api/compare', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt: prompt, ollama_model: model, temperature: 0.7 })
  });
  var data = await response.json();

  var ds = data.deepseek;
  document.getElementById('cmp-deepseek').textContent = ds.greska ? ('Greška: ' + ds.greska) : ds.tekst;
  document.getElementById('cmp-ds-meta').textContent = ds.greska ? '' :
    ds.trajanje_ms + ' ms | in=' + ds.tokeni_input + ' out=' + ds.tokeni_output;

  var ol = data.ollama;
  document.getElementById('cmp-ollama').textContent = ol.greska ? ('Greška: ' + ol.greska) : ol.tekst;
  document.getElementById('cmp-ol-meta').textContent = ol.greska ? '' :
    ol.trajanje_ms + ' ms | model=' + ol.model;
}

async function pokreniStream() {
  var prompt = document.getElementById('stream-prompt').value.trim();
  if (!prompt) return;

  var out = document.getElementById('stream-output');
  out.textContent = '';

  var model = document.getElementById('chat-model').value || defaultModel;
  var response = await fetch('/api/stream', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ prompt: prompt, model: model })
  });

  var reader = response.body.getReader();
  var decoder = new TextDecoder();
  var buffer = '';

  while (true) {
    var result = await reader.read();
    if (result.done) break;
    buffer += decoder.decode(result.value, { stream: true });
    var lines = buffer.split('\n');
    buffer = lines.pop();
    for (var i = 0; i < lines.length; i++) {
      var line = lines[i].trim();
      if (line.startsWith('data: ')) {
        var payload = line.slice(6);
        if (payload === '[DONE]') continue;
        try {
          var parsed = JSON.parse(payload);
          if (parsed.token) out.textContent += parsed.token;
        } catch (e) { /* skip */ }
      }
    }
  }
}

document.getElementById('btn-send').addEventListener('click', posaljiPoruku);
document.getElementById('chat-input').addEventListener('keydown', function (e) {
  if (e.key === 'Enter') posaljiPoruku();
});
document.getElementById('btn-clear').addEventListener('click', function () {
  historija = [];
  renderChat();
  document.getElementById('chat-meta').textContent = '';
});
document.getElementById('btn-compare').addEventListener('click', usporediModele);
document.getElementById('btn-stream').addEventListener('click', pokreniStream);
document.getElementById('btn-refresh-status').addEventListener('click', ucitajStatus);

ucitajStatus();
