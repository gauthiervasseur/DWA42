/* DWA42 - DataWise Academy brand marks, inline so the single-file build needs no image files.
 * The emblem is the DWA bridge in its orange sun, redrawn as SVG from res/logo/dwa.png
 * (the orange disc is #FF9100). The bridge paints in currentColor, so CSS picks white
 * on the black bar or black on a light surface. */
(function () {
  'use strict';
  const T = (window.DWA42 = window.DWA42 || {});

  const VIEWBOX = '70 50 698 880';
  const TOWER = 'M316 57H344V90H493V57H521V90L532 940H306ZM357 281V198A42 42 0 0 1 399 156H442A42 42 0 0 1 484 198V281A12 12 0 0 1 472 293H369A12 12 0 0 1 357 281ZM357 492V409A42 42 0 0 1 399 367H442A42 42 0 0 1 484 409V492A12 12 0 0 1 472 504H369A12 12 0 0 1 357 492ZM357 756V631A42 42 0 0 1 399 589H442A42 42 0 0 1 484 631V756A12 12 0 0 1 472 768H369A12 12 0 0 1 357 756ZM357 940V910A63.5 63.5 0 0 1 484 910V940Z';
  const CABLES = 'M318 92C296 260 205 560 106 732 M314 228L249 432V905M249 462L185 612V870M185 640L128 752V800 M520 92C542 260 633 560 732 732 M524 228L589 432V905M589 462L653 612V870M653 640L710 752V800';
  let uid = 0;

  /** The emblem; each copy gets its own clip id so several can share a page. */
  function emblemSVG(cls, bridge) {
    const id = 'dwaClip' + (++uid);
    return `<svg class="${cls}" viewBox="${VIEWBOX}" aria-hidden="true">` +
      `<defs><clipPath id="${id}"><circle cx="419" cy="590" r="338"/><rect width="838" height="590"/></clipPath></defs>` +
      `<circle cx="419" cy="590" r="338" fill="#ff9100"/>` +
      `<g clip-path="url(#${id})" fill="${bridge}"><path fill-rule="evenodd" d="${TOWER}"/>` +
      `<path d="${CABLES}" fill="none" stroke="${bridge}" stroke-width="16"/></g></svg>`;
  }

  // App icon: black tile, white bridge in the orange sun, orange 42.
  const icon = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#161616"/>` +
    `<svg x="13" y="4" width="38" height="38" viewBox="${VIEWBOX}">` + emblemSVG('', '#ffffff').replace(/^<svg[^>]*>/, '') +
    `<text x="32" y="60" text-anchor="middle" font-family="Montserrat, Arial, Helvetica, sans-serif" font-size="20" font-weight="700" fill="#ff9100">42</text></svg>`;

  T.Brand = {
    get emblem() { return emblemSVG('dwa-emblem', 'currentColor'); },
    get logo() { return emblemSVG('dwa-logo', 'currentColor'); },
    icon,
    iconURL: 'data:image/svg+xml,' + encodeURIComponent(icon),
  };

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
