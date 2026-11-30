document.querySelectorAll('.disclosure').forEach(button => {
  button.addEventListener('click', () => {
    const row = document.getElementById(button.getAttribute('aria-controls'));
    if (!row) return;
    row.hidden = !row.hidden;
    button.setAttribute('aria-expanded', String(!row.hidden));
  });
});
document.querySelectorAll('[data-confirm]').forEach(button => {
  button.addEventListener('click', event => {
    if (!window.confirm(button.dataset.confirm)) event.preventDefault();
  });
});

/* Ask for a fresh name before every audited submission, including downloads.
   Without dialog support the server renders the equivalent confirmation form. */
const operatorDialog = document.getElementById('operator-dialog');
const operatorPrompt = document.getElementById('operator-prompt');
const operatorName = document.getElementById('operator-name');
const operatorAction = document.getElementById('operator-action');
if (operatorDialog && operatorPrompt && operatorName && typeof operatorDialog.showModal === 'function') {
  let pending = null;
  const authorized = new WeakSet();
  document.querySelectorAll('form[method="post"]').forEach(form => {
    if (!form.querySelector('button[name="action"]')) return;
    form.addEventListener('submit', event => {
      if (authorized.has(form)) {
        authorized.delete(form);
        return;
      }
      event.preventDefault();
      const submitter = event.submitter || form.querySelector('button[name="action"]');
      pending = { form, submitter };
      operatorName.value = '';
      operatorName.setCustomValidity('');
      operatorAction.textContent = submitter ? submitter.textContent.trim() : 'سجّل اسمك قبل تنفيذ العملية.';
      operatorDialog.showModal();
      operatorName.focus();
    });
  });
  operatorName.addEventListener('input', () => operatorName.setCustomValidity(''));
  document.getElementById('operator-cancel').addEventListener('click', () => operatorDialog.close());
  operatorDialog.addEventListener('close', () => { pending = null; operatorName.value = ''; });
  operatorPrompt.addEventListener('submit', event => {
    event.preventDefault();
    if (!pending) return;
    const name = operatorName.value.trim();
    if (name.length < 2) {
      operatorName.setCustomValidity('يرجى إدخال اسمك الحقيقي.');
      operatorName.reportValidity();
      return;
    }
    const { form, submitter } = pending;
    let input = form.querySelector('input[name="operator_name"]');
    if (!input) {
      input = document.createElement('input');
      input.type = 'hidden';
      input.name = 'operator_name';
      form.append(input);
    }
    input.value = name;
    pending = null;
    operatorDialog.close();
    authorized.add(form);
    try { form.requestSubmit(submitter || undefined); }
    finally {
      authorized.delete(form);
      // Synchronous form submission has already serialized the value.
      input.remove();
    }
  });
}
