async function ingestFiles(ev) {
  ev.preventDefault();
  const filesInput = document.getElementById('files');
  if (!filesInput.files.length) {
    alert('Please choose at least one file.');
    return;
  }
  const fd = new FormData();
  for (const f of filesInput.files) fd.append('files', f);
  try {
    const res = await fetch('/ingest', { method: 'POST', body: fd });
    const text = await res.text();
    if (!res.ok) {
      document.getElementById('ingestResult').textContent = 'Error: ' + res.status + ' ' + text;
      return;
    }
    const data = JSON.parse(text);
    document.getElementById('ingestResult').textContent = JSON.stringify(data, null, 2);
  } catch (err) {
    document.getElementById('ingestResult').textContent = 'Error: ' + err;
  }
}

async function askQuestion() {
  const q = document.getElementById('question').value.trim();
  const k = parseInt(document.getElementById('k').value || '6', 10);
  if (!q) {
    alert('Enter a question');
    return;
  }
  try {
    const res = await fetch('/query', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question: q, k }),
    });
    const text = await res.text();
    if (!res.ok) {
      document.getElementById('answer').textContent = 'Error: ' + res.status + ' ' + text;
      return;
    }
    const data = JSON.parse(text);
    document.getElementById('answer').textContent = data.answer || '';
    const ctxEl = document.getElementById('contexts');
    ctxEl.innerHTML = '';
    (data.contexts || []).forEach((c) => {
      const li = document.createElement('li');
      li.textContent = c;
      ctxEl.appendChild(li);
    });
  } catch (err) {
    document.getElementById('answer').textContent = 'Error: ' + err;
  }
}

document.getElementById('ingestForm').addEventListener('submit', ingestFiles);
document.getElementById('askBtn').addEventListener('click', askQuestion);