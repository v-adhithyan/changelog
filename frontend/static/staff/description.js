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
