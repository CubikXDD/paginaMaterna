(() => {
  document.querySelectorAll('[data-test-user]').forEach(button => button.addEventListener('click', () => {
    const username = document.getElementById('id_username');
    const password = document.getElementById('id_password');
    if (username && password) {
      username.value = button.dataset.testUser;
      password.value = button.dataset.testPassword;
      document.getElementById('login-submit')?.focus();
    }
  }));
  const birth = document.getElementById('id_fecha_nacimiento');
  const ageLabel = document.getElementById('calculated-age');
  function showAge() {
    if (!birth || !ageLabel) return;
    const birthDate = new Date(`${birth.value}T12:00:00`);
    const reference = new Date(`${ageLabel.dataset.reference}T12:00:00`);
    if (!birth.value || Number.isNaN(birthDate.getTime()) || birthDate > reference) {
      ageLabel.textContent = 'Completa una fecha válida';
      return;
    }
    let age = reference.getFullYear() - birthDate.getFullYear();
    if (reference.getMonth() < birthDate.getMonth() || (reference.getMonth() === birthDate.getMonth() && reference.getDate() < birthDate.getDate())) age--;
    ageLabel.textContent = `${age} años`;
  }
  if (birth) { birth.addEventListener('change', showAge); if (birth.value) showAge(); }
  document.querySelectorAll('[data-print]').forEach(button => button.addEventListener('click', () => window.print()));
  const errors = document.getElementById('form-errors');
  if (errors) errors.focus();
  const form = document.getElementById('registration-form');
  if (form) form.addEventListener('submit', () => {
    const button = document.getElementById('save-button');
    if (button) { button.disabled = true; button.textContent = 'Guardando registro…'; }
  });
  window.addEventListener('pageshow', () => {
    const button = document.getElementById('save-button');
    if (button && button.disabled) { button.disabled = false; button.textContent = button.dataset.submitLabel || 'Guardar registro'; }
  });
})();
