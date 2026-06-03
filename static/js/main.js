// Animate score bars on load
document.addEventListener('DOMContentLoaded', () => {
  // Trigger score bar animations
  const fills = document.querySelectorAll('.score-fill');
  fills.forEach(el => {
    const w = el.style.width;
    el.style.width = '0';
    setTimeout(() => { el.style.width = w; }, 100);
  });

  // Animate stat numbers
  const statEls = document.querySelectorAll('.stat-num');
  statEls.forEach(el => {
    const target = parseFloat(el.textContent);
    if (!isNaN(target)) animateNum(el, target);
  });
});

function animateNum(el, target) {
  const isFloat = String(target).includes('.');
  const duration = 800;
  const start = performance.now();
  function tick(now) {
    const t = Math.min((now - start) / duration, 1);
    const val = t * target;
    el.textContent = isFloat ? val.toFixed(1) + '%' : Math.round(val);
    if (t < 1) requestAnimationFrame(tick);
  }
  requestAnimationFrame(tick);
}

// Toast notifications
window.showToast = function(msg, type = 'success') {
  const t = document.createElement('div');
  t.className = `toast toast--${type}`;
  t.textContent = msg;
  Object.assign(t.style, {
    position: 'fixed', bottom: '2rem', right: '2rem',
    background: type === 'success' ? '#16a34a' : '#dc2626',
    color: '#fff', padding: '.8rem 1.4rem',
    borderRadius: '10px', fontWeight: '600', fontSize: '.88rem',
    boxShadow: '0 4px 20px rgba(0,0,0,.15)',
    zIndex: 9999, animation: 'fadeIn .3s ease both'
  });
  document.body.appendChild(t);
  setTimeout(() => t.remove(), 3000);
};
