const stage = document.querySelector('.mascot-stage');
const toggle = document.querySelector('.motion-toggle');

if (stage && toggle) {
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let userPaused = false;

  function updateMotion() {
    const running = !reducedMotion.matches && !userPaused;
    stage.dataset.motion = running ? 'running' : 'paused';
    toggle.hidden = reducedMotion.matches;
    toggle.setAttribute('aria-pressed', String(running));
    toggle.textContent = running ? 'Ⅱ 움직임 멈추기' : '▷ 움직임 켜기';
  }

  toggle.addEventListener('click', () => {
    userPaused = !userPaused;
    updateMotion();
  });
  reducedMotion.addEventListener('change', updateMotion);
  updateMotion();
}
