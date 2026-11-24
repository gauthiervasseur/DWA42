/* QX42 - INFINITI brand marks, inline so the single-file build needs no image files.
 * Paths from infiniti/assets/infiniti-logo-*.svg and infiniti-emblem-*.svg; they
 * paint in currentColor, so CSS picks white on navy or navy on white. */
(function () {
  'use strict';
  const T = (window.QX42 = window.QX42 || {});

  const EMBLEM_PATH = 'm580.21 5.9374c-114.06 0-206.04 48.386-206.04 105.73 0 32.188 37.969 57.344 95.26 71.615l98.906-119.01h11.875l-85.99 173.39c-92.969-17.24-160.16-60.677-160.16-114.06 0-68.281 110.21-123.59 246.15-123.59 136.3 0 246.51 55.312 246.51 123.59 0 53.386-67.187 96.823-160.47 114.06l-86.042-173.39h13.177l99.01 119.01c56.25-14.271 94.219-39.427 94.219-71.615 0-57.344-92.24-105.73-206.41-105.73z';
  const WORD_PATHS = [
    'm0 361.25h16.927v92.812h-16.927z',
    'm504.11 361.25h17.188v92.812h-17.188z',
    'm329.11 454.06v-92.812h70.104v12.292h-53.177v28.177h37.969v13.229h-37.969v39.115z',
    'm989.69 454.06v-80.521h-31.979v-12.292h81.042v12.292h-32.136v80.521z',
    'm834.58 361.25h17.864v92.812h-17.864z',
    'm1143.9 361.25h16.927v92.812h-16.927z',
    'm706.25 454.06-53.958-66.302v66.302h-15.885v-92.812h12.969l53.958 65.625v-65.625h16.094v92.812z',
    'm202.14 454.06-53.281-66.302v66.302h-16.927v-92.812h12.917l54.219 65.625v-65.625h15.99v92.812z',
  ];

  const emblem = `<svg class="inf-emblem" viewBox="330 0 500 195" fill="currentColor" aria-hidden="true"><path d="${EMBLEM_PATH}"/></svg>`;
  const logo = `<svg class="inf-logo" viewBox="0 0 1160.8 454.06" fill="currentColor" role="img" aria-label="INFINITI"><path d="${EMBLEM_PATH}"/>${WORD_PATHS.map((d) => `<path d="${d}"/>`).join('')}</svg>`;

  // App icon: navy tile, white emblem, taupe 42.
  const icon = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#020b24"/>` +
    `<svg x="7" y="9" width="50" height="19.5" viewBox="330 0 500 195"><path fill="#ffffff" d="${EMBLEM_PATH}"/></svg>` +
    `<text x="32" y="55" text-anchor="middle" font-family="Helvetica Neue, Helvetica, Arial, sans-serif" font-size="23" font-weight="700" letter-spacing="1" fill="#b0a591">42</text></svg>`;

  T.Brand = { emblem, logo, icon, iconURL: 'data:image/svg+xml,' + encodeURIComponent(icon) };

  function mount() {
    document.querySelectorAll('[data-brand]').forEach((el) => { el.innerHTML = T.Brand[el.dataset.brand] || ''; });
    let link = document.querySelector('link[rel="icon"]');
    if (!link) { link = document.createElement('link'); link.rel = 'icon'; document.head.appendChild(link); }
    link.type = 'image/svg+xml';
    link.href = T.Brand.iconURL;
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mount);
  else mount();
})();
