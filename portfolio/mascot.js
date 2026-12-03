const root = document.documentElement;
const stage = document.querySelector('.mascot-stage');
const toggle = document.querySelector('.motion-toggle');
const sprite = document.querySelector('.mascot-sprite');
const still = document.querySelector('.mascot-image');
const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');
const finePointer = window.matchMedia('(hover: hover) and (pointer: fine)');
let userPaused = false;
let spriteReady = false;
const cards = [...document.querySelectorAll('.hero-intro, .identity, .white-card, .hobby, .values, .projects')];
const tiltCards = [...document.querySelectorAll('.white-card, .hobby')];

function resetTilt(card) {
  card.style.removeProperty('--tilt-x');
  card.style.removeProperty('--tilt-y');
  card.style.removeProperty('--light-x');
  card.style.removeProperty('--light-y');
  card.classList.remove('pointer-active');
}

function updateMotion() {
  const running = !reducedMotion.matches && !userPaused;
  root.dataset.pageMotion = running ? 'running' : 'paused';
  if (stage) stage.dataset.motion = root.dataset.pageMotion;
  if (toggle) {
    toggle.hidden = reducedMotion.matches;
    toggle.setAttribute('aria-pressed', String(running));
    toggle.textContent = running ? 'Ⅱ 모션 멈추기' : '▷ 모션 켜기';
  }
  if (sprite && still) {
    sprite.hidden = !spriteReady || reducedMotion.matches;
    still.hidden = !sprite.hidden;
  }
  if (!running) {
    cards.forEach(card => card.classList.add('is-visible'));
    tiltCards.forEach(resetTilt);
  }
}

toggle?.addEventListener('click', () => {
  userPaused = !userPaused;
  updateMotion();
});
reducedMotion.addEventListener('change', updateMotion);
updateMotion();

// Keep the original image until the entire animation atlas loads.
if (sprite && still) {
  const atlas = new Image();
  atlas.onload = () => { spriteReady = true; updateMotion(); };
  atlas.src = new URL('./assets/juan-mascot-wave.png', document.baseURI).href;
}

if ('IntersectionObserver' in window && root.dataset.pageMotion === 'running') {
  const observer = new IntersectionObserver(entries => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.classList.add('is-visible');
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: .08, rootMargin: '0px 0px 30px 0px' });
  cards.forEach((card, index) => {
    card.classList.add('reveal-card');
    card.style.setProperty('--reveal-delay', `${(index % 2) * 80}ms`);
    observer.observe(card);
  });
}

// Pointer effects schedule a frame only while the pointer moves.
tiltCards.forEach(card => {
  card.classList.add('tilt-card');
  let frame = 0;
  card.addEventListener('pointermove', event => {
    if (!finePointer.matches || root.dataset.pageMotion !== 'running') return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(() => {
      frame = 0;
      if (!card.matches(':hover') || root.dataset.pageMotion !== 'running') return;
      const bounds = card.getBoundingClientRect();
      const x = Math.max(0, Math.min(1, (event.clientX - bounds.left) / bounds.width));
      const y = Math.max(0, Math.min(1, (event.clientY - bounds.top) / bounds.height));
      card.style.setProperty('--tilt-x', `${(y - .5) * -4}deg`);
      card.style.setProperty('--tilt-y', `${(x - .5) * 4}deg`);
      card.style.setProperty('--light-x', `${x * 100}%`);
      card.style.setProperty('--light-y', `${y * 100}%`);
      card.classList.add('pointer-active');
    });
  });
  card.addEventListener('pointerleave', () => { cancelAnimationFrame(frame); resetTilt(card); });
});

let scrollFrame = 0;
function updateProgress() {
  scrollFrame = 0;
  const total = root.scrollHeight - root.clientHeight;
  root.style.setProperty('--scroll-progress', total > 0 ? Math.min(1, Math.max(0, scrollY / total)) : 0);
}
window.addEventListener('scroll', () => {
  if (!scrollFrame) scrollFrame = requestAnimationFrame(updateProgress);
}, { passive: true });
window.addEventListener('resize', updateProgress);
window.addEventListener('load', updateProgress, { once: true });
updateProgress();
