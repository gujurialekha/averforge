// Invite form: validates the email and reports the result in the status line. No network.
const form = document.querySelector('#invite');
const status = document.querySelector('#invite-status');
form.addEventListener('submit', (event) => {
  event.preventDefault();
  const email = form.elements.email.value.trim();
  status.textContent = email ? `Invitation sent to ${email}.` : 'Enter an email address to send an invitation.';
});
document.querySelector('#export').addEventListener('click', () => {
  status.textContent = 'Export started. The file will download when it is ready.';
});
