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
document.addEventListener('DOMContentLoaded', function () {
  var lockedControls = document.querySelectorAll(
    '#staff-editor-form :is(input:not([type=hidden]), select, textarea):disabled'
  );

  lockedControls.forEach(function (field, index) {
    var group = field.closest('.form-group');
    if (!group || group.classList.contains('staff-locked-field')) return;

    var label = field.labels && field.labels[0];
    var trigger = document.createElement('button');
    trigger.type = 'button';
    trigger.className = 'staff-locked-trigger';
    trigger.textContent = 'Locked';
    if (label) trigger.setAttribute('aria-label', label.textContent.replace(/\*/g, '').trim() + ' (locked)');

    var tooltip = document.createElement('span');
    tooltip.id = 'staff-locked-tooltip-' + index;
    tooltip.className = 'staff-locked-tooltip';
    tooltip.setAttribute('role', 'tooltip');
    tooltip.textContent = 'Contact support for help with this field.';
    trigger.setAttribute('aria-describedby', tooltip.id);
    var description = field.getAttribute('aria-describedby');
    field.setAttribute('aria-describedby', description ? description + ' ' + tooltip.id : tooltip.id);

    group.classList.add('staff-locked-field');
    if (label && group.contains(label)) label.after(trigger);
    else group.prepend(trigger);
    group.append(tooltip);

    group.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') group.classList.add('tooltip-dismissed');
    });
    group.addEventListener('pointerenter', function () {
      group.classList.remove('tooltip-dismissed');
    });
    trigger.addEventListener('focus', function () {
      group.classList.remove('tooltip-dismissed');
    });
    trigger.addEventListener('click', function () {
      group.classList.remove('tooltip-dismissed');
      trigger.focus();
    });
  });
});

// Ask before following an existing delete route.
document.addEventListener('click', function (event) {
  var action = event.target.closest('[data-confirm-delete]');
  if (action && !window.confirm('Delete this item?')) {
    event.preventDefault();
  }
});

document.addEventListener('DOMContentLoaded', function () {
  var editors = new Map();
  if (window.CodeMirror) {
    document.querySelectorAll('[data-code-mode]').forEach(function (field) {
      var editor = window.CodeMirror.fromTextArea(field, {
        mode: field.dataset.codeMode,
        lineNumbers: true,
        lineWrapping: true,
        readOnly: field.readOnly,
        screenReaderLabel: field.getAttribute('aria-labelledby')
          ? document.getElementById(field.getAttribute('aria-labelledby')).textContent
          : field.labels[0].textContent.trim()
      });
      editors.set(field, editor);
    });
  }

  document.querySelectorAll('[data-copy-widget-code]').forEach(function (button) {
    var snippet = document.getElementById(button.dataset.copyWidgetCode);
    var status = button.closest('.widget-snippet').querySelector('.widget-copy-status');
    var editor = editors.get(snippet);
    var copyLabel = button.textContent;
    var resetTimer;

    function selectCode() {
      if (editor) {
        editor.focus();
        editor.execCommand('selectAll');
      } else {
        snippet.focus();
        snippet.select();
      }
    }

    button.addEventListener('click', async function () {
      window.clearTimeout(resetTimer);
      button.textContent = copyLabel;

      try {
        if (navigator.clipboard && window.isSecureContext) {
          await navigator.clipboard.writeText(snippet.value);
        } else {
          selectCode();
          if (!document.execCommand('copy')) throw new Error('Copy unavailable');
          button.focus();
        }
        button.textContent = 'Copied';
        status.textContent = 'Embed code copied.';
        resetTimer = window.setTimeout(function () {
          button.textContent = copyLabel;
          status.textContent = '';
        }, 1600);
      } catch (error) {
        selectCode();
        status.textContent = 'Code selected. Use your keyboard to copy it.';
      }
    });
  });
});
