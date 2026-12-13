const signupTerm = document.querySelector('.auth-term');
const signupTerms = ['updates', 'changelog', 'release notes'];
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
let currentTerm = 0;

window.setInterval(function () {
  if (reducedMotion.matches) {
    signupTerm.textContent = signupTerms[0];
    currentTerm = 0;
    return;
  }
  currentTerm = (currentTerm + 1) % signupTerms.length;
  signupTerm.textContent = signupTerms[currentTerm];
}, 2000);

const signupForm = document.querySelector('[data-name-check]');
const pageName = signupForm.elements.company_name;
const nameStatus = signupForm.querySelector('#signup-name-status');
const nameTooltip = signupForm.querySelector('.signup-name-tooltip');

pageName.labels[0].after(nameTooltip);
nameTooltip.hidden = false;
const descriptions = pageName.getAttribute('aria-describedby');
pageName.setAttribute('aria-describedby', [descriptions, 'signup-name-help', nameStatus.id].filter(Boolean).join(' '));

let timer;
let request;
function checkPageName() {
  clearTimeout(timer);
  if (request) request.abort();
  nameStatus.textContent = '';
  nameStatus.removeAttribute('data-available');

  const name = pageName.value.trim();
  if (!name) return;

  timer = setTimeout(async function () {
    const controller = new AbortController();
    request = controller;
    nameStatus.textContent = 'Checking availability…';
    try {
      const url = new URL(signupForm.dataset.nameCheck, window.location.origin);
      url.searchParams.set('name', name);
      const response = await fetch(url, { signal: controller.signal });
      if (!response.ok) throw new Error('Availability check failed');
      const result = await response.json();
      if (controller.signal.aborted) return;
      nameStatus.dataset.available = result.available;
      nameStatus.textContent = result.message;
    } catch (error) {
      if (!controller.signal.aborted) {
        nameStatus.textContent = 'Couldn’t check availability. You can still submit the form.';
      }
    }
  }, 350);
}

pageName.addEventListener('input', checkPageName);
checkPageName();
