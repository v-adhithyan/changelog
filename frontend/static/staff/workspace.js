document.addEventListener('DOMContentLoaded', function () {
  var navigation = document.querySelector('.workspace-nav');
  var path = window.location.pathname;
  var current = null;
  if (navigation) {
    navigation.querySelectorAll('.nav-group-links > a').forEach(function (link) {
      var target = link.getAttribute('href');
      if (path === target || (target !== '/staff' && path.indexOf(target + '/') === 0)) {
        if (!current || target.length > current.getAttribute('href').length) current = link;
      }
    });
    if (!current && /^\/staff\/(?:create-changelog$|(?:edit-changelog|changelog)\/)/.test(path)) {
      current = navigation.querySelector('#menu-dashboard');
    }
    if (current) {
      current.classList.add('active');
      current.setAttribute('aria-current', path === current.getAttribute('href') ? 'page' : 'location');
    }
    var desktopToggle = navigation.querySelector('.desktop-nav-toggle');
    desktopToggle.addEventListener('click', function () {
      var collapsed = document.body.classList.toggle('workspace-nav-collapsed');
      var label = collapsed ? 'Expand sidebar' : 'Collapse sidebar';
      desktopToggle.setAttribute('aria-expanded', String(!collapsed));
      desktopToggle.setAttribute('aria-label', label);
      desktopToggle.title = label;
    });
    var toggle = navigation.querySelector('.mobile-nav-toggle');
    toggle.addEventListener('click', function () {
      var expanded = navigation.classList.toggle('is-open');
      toggle.setAttribute('aria-expanded', String(expanded));
    });
    document.addEventListener('keydown', function (event) {
      if (event.key === 'Escape' && navigation.classList.contains('is-open')) {
        navigation.classList.remove('is-open'); toggle.setAttribute('aria-expanded', 'false'); toggle.focus();
      }
    });
  }
  var main = document.querySelector('.section-wrapper');
  if (main) { main.id = 'main-content'; main.setAttribute('tabindex', '-1'); }
  var login = document.querySelector('#login_form');
  if (login) {
    var email = login.querySelector('input[name=email]');
    var password = login.querySelector('input[name=password]');
    if (email) { email.setAttribute('autocomplete', 'username'); email.setAttribute('placeholder', 'you@company.com'); }
    if (password) {
      password.setAttribute('autocomplete', 'current-password'); password.setAttribute('placeholder', 'Enter your password');
      var wrap = document.createElement('div'); wrap.className = 'password-control';
      password.parentNode.insertBefore(wrap, password); wrap.appendChild(password);
      var reveal = document.createElement('button'); reveal.type = 'button'; reveal.className = 'password-toggle'; reveal.textContent = 'Show'; reveal.setAttribute('aria-label', 'Show password'); reveal.setAttribute('aria-pressed', 'false');
      reveal.addEventListener('click', function () {
        var show = password.type === 'password'; password.type = show ? 'text' : 'password';
        reveal.textContent = show ? 'Hide' : 'Show'; reveal.setAttribute('aria-label', show ? 'Hide password' : 'Show password'); reveal.setAttribute('aria-pressed', String(show));
      }); wrap.appendChild(reveal);
    }
  }
});
// Ask before following an existing delete route.
document.addEventListener('click', function (event) {
  var action = event.target.closest('[data-confirm-delete]');
  if (action && !window.confirm('Delete this item?')) {
    event.preventDefault();
  }
});

document.addEventListener('DOMContentLoaded', function () {
  var motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  var summary = document.querySelector('.management-summary');
  if (!summary || motion.matches) return;

  var text = summary.textContent.trim();
  if (!text) return;

  var letters = Array.from(text);
  var original = document.createElement('span');
  original.className = 'summary-original';
  original.textContent = text;
  var reveal = document.createElement('span');
  reveal.className = 'summary-reveal';
  reveal.setAttribute('aria-hidden', 'true');

  summary.classList.add('is-typing');
  summary.replaceChildren(original, reveal);

  var started = performance.now();
  var duration = Math.min(1050, letters.length * 18);

  function type(now) {
    var progress = Math.min(1, (now - started) / duration);
    if (progress >= 1 || motion.matches) {
      summary.textContent = text;
      summary.classList.remove('is-typing');
      return;
    }
    reveal.textContent = letters.slice(0, Math.floor(progress * letters.length)).join('');
    window.requestAnimationFrame(type);
  }

  window.requestAnimationFrame(type);
});
