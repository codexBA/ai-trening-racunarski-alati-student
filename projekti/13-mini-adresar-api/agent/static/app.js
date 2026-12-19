/**
 * Mini Adresar API — stateless chat + function calling tool trace
 */
var chatArea = document.getElementById('chat-area');
var msgInput = document.getElementById('msg-input');
var btnSend = document.getElementById('btn-send');
var meta = document.getElementById('meta');
var toolTrace = document.getElementById('tool-trace');
var adresarApiUrl = null;

function escapeHtml(text) {
  var d = document.createElement('div');
  d.textContent = text;
  return d.innerHTML;
}

function addMessage(role, text, label) {
  if (chatArea.classList.contains('empty')) {
    chatArea.classList.remove('empty');
    chatArea.innerHTML = '';
  }
  var div = document.createElement('div');
  div.className = 'msg msg-' + role;
  div.innerHTML =
    '<div class="msg-label">' + escapeHtml(label) + '</div>' +
    '<div class="bubble">' + escapeHtml(text) + '</div>';
  chatArea.appendChild(div);
  chatArea.scrollTop = chatArea.scrollHeight;
}

async function loadConfig() {
  try {
    var response = await fetch('/api/config');
    if (response.ok) {
      var data = await response.json();
      adresarApiUrl = data.adresar_api_url;
    }
  } catch (err) {
    console.warn('Nije moguće učitati /api/config:', err);
  }
}

async function sendQuestion(pitanje) {
  var text = (pitanje || msgInput.value).trim();
  if (!text) return;

  addMessage('user', text, 'Vi');
  msgInput.value = '';
  btnSend.disabled = true;
  btnSend.textContent = 'Čekam...';
  toolTrace.textContent = '[]';
  meta.textContent = 'AI razmišlja i možda poziva alate...';

  try {
    var response = await fetch('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ pitanje: text, tool_choice: 'auto' })
    });

    if (!response.ok) {
      var err = await response.json();
      throw new Error(err.detail || ('HTTP ' + response.status));
    }

    var data = await response.json();
    addMessage('assistant', data.odgovor, 'Asistent');
    toolTrace.textContent = "Praćenje alata onemogućeno u jednostavnom prikazu.";
    meta.textContent =
      'Model: ' + data.model +
      ' | ' + data.trajanje_ms + ' ms';
  } catch (err) {
    addMessage('assistant', 'Greška: ' + err.message, 'Sistem');
    meta.textContent = '';
  } finally {
    btnSend.disabled = false;
    btnSend.textContent = 'Pošalji';
    msgInput.focus();
  }
}

async function direktniTest() {
  var name = document.getElementById('direct-name').value.trim();
  if (!name) return;

  var output = document.getElementById('direct-output');
  output.textContent = 'Učitavam...';

  if (!adresarApiUrl) {
    await loadConfig();
  }
  if (!adresarApiUrl) {
    output.textContent = 'Greška: adresar API URL nije konfigurisan.';
    return;
  }

  try {
    var url = adresarApiUrl + '/osoba/' + encodeURIComponent(name);
    var response = await fetch(url);
    var data = await response.json();
    if (!response.ok && data.detail) {
      output.textContent = JSON.stringify(data.detail, null, 2);
    } else {
      output.textContent = JSON.stringify(data, null, 2);
    }
  } catch (err) {
    output.textContent = 'Greška: ' + err.message;
  }
}

document.getElementById('chip-row').addEventListener('click', function (e) {
  if (e.target.classList.contains('chip')) {
    sendQuestion(e.target.getAttribute('data-q'));
  }
});

btnSend.addEventListener('click', function () { sendQuestion(); });
msgInput.addEventListener('keydown', function (e) {
  if (e.key === 'Enter' && !btnSend.disabled) sendQuestion();
});

document.getElementById('btn-direct').addEventListener('click', direktniTest);

var testPanel = document.getElementById('test-panel');
var toggleIcon = document.getElementById('toggle-icon');
var testVisible = true;

document.getElementById('toggle-test').addEventListener('click', function () {
  testVisible = !testVisible;
  testPanel.style.display = testVisible ? 'block' : 'none';
  toggleIcon.textContent = testVisible ? '▼' : '▶';
});

loadConfig();
msgInput.focus();
