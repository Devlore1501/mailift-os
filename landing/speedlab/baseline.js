
// ─── Reveal on scroll ─────────────────────────────────────────
// Elementi visibili di default; animazione applicata solo se supportata
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
if (!reduced && 'IntersectionObserver' in window) {
  document.querySelectorAll('.reveal').forEach(el => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(20px)';
  });
  const obs = new IntersectionObserver(entries => {
    entries.forEach(e => {
      if (e.isIntersecting) {
        e.target.style.opacity = '1';
        e.target.style.transform = 'none';
        obs.unobserve(e.target);
      }
    });
  }, { threshold: 0.08, rootMargin: '0px 0px -30px 0px' });
  document.querySelectorAll('.reveal').forEach(el => obs.observe(el));
}

// ─── Sticky CTA ───────────────────────────────────────────────
const sticky = document.getElementById('stickyCta');
const hero   = document.querySelector('.hero');
const audit  = document.getElementById('audit');
function toggleSticky() {
  const pastHero  = scrollY > hero.offsetHeight * 0.8;
  const nearAudit = audit.getBoundingClientRect().top < innerHeight * 0.75;
  sticky.classList.toggle('show', pastHero && !nearAudit);
}
addEventListener('scroll', toggleSticky, { passive: true });
toggleSticky();

// ─── Form validation ──────────────────────────────────────────
const form   = document.getElementById('auditForm');
const status = document.getElementById('formStatus');
const fields = [
  ['name',    v => v.trim().length > 1,                                          'Inserisci il tuo nome.'],
  ['email',   v => /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v),                        'Inserisci un'email di lavoro valida.'],
  ['website', v => { try { const u = new URL(v); return /^https?:$/.test(u.protocol); } catch { return false; } }, 'Inserisci un URL completo, ad esempio https://azienda.it.'],
  ['revenue', v => !!v, 'Seleziona il fatturato annuale.'],
  ['adspend', v => !!v, 'Seleziona l'investimento advertising.'],
];
function validate() {
  let ok = true;
  fields.forEach(([id, test, msg]) => {
    const el  = document.getElementById(id);
    const err = document.getElementById(id + 'Error');
    const valid = test(el.value);
    err.textContent = valid ? '' : msg;
    el.setAttribute('aria-invalid', String(!valid));
    if (!valid) ok = false;
  });
  const p  = document.getElementById('privacy');
  const pe = document.getElementById('privacyError');
  pe.textContent = p.checked ? '' : 'Devi accettare la privacy policy.';
  if (!p.checked) ok = false;
  return ok;
}
form.addEventListener('submit', async e => {
  e.preventDefault();
  status.className = 'form-status';
  if (!validate()) {
    status.textContent = 'Controlla i campi evidenziati.';
    status.classList.add('show', 'fail');
    return;
  }
  const endpoint = form.dataset.endpoint.trim();
  if (!endpoint) {
    status.textContent = 'Form validato correttamente. Collega ora il webhook o il calendario nel punto indicato nel codice.';
    status.classList.add('show', 'success');
    return;
  }
  try {
    const res = await fetch(endpoint, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(Object.fromEntries(new FormData(form))),
    });
    if (!res.ok) throw new Error();
    status.textContent = 'Richiesta inviata. Ti contatteremo per il prossimo passaggio.';
    status.classList.add('show', 'success');
    form.reset();
  } catch {
    status.textContent = 'Non siamo riusciti a inviare la richiesta. Riprova o contattaci direttamente.';
    status.classList.add('show', 'fail');
  }
});
