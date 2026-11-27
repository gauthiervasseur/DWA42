/* DWA42 - visualization themes loaded from a plain CSS file.
 *
 * A theme is ordinary CSS. DWA42 reads custom properties named --dwa42-*
 * (from any rule), plus plain font-family / color / background on :root,
 * html, body or .dwa42 as fallbacks. Theme files that use the older
 * --qx42-* and --crossfoot-* names load too (they are read as --dwa42-*). @import and @font-face rules are
 * injected into the page so web fonts load.
 */
(function () {
  'use strict';
  const T = (window.DWA42 = window.DWA42 || {});

  // Default: the DWA theme, from styles/dwa.css: black ink on white, black table
  // headers, cream #FFF3E6 totals, Montserrat (embedded in DWA42.html, so it shows
  // on every computer). No blue: the categorical palette leads with the brand orange
  // (deepened to #D96F00 so marks keep 3:1 on white) and the DWA deep green #176C44,
  // then purple, red, teal, gold, rose and olive. The heat ramp is one orange hue,
  // cream to deep orange. Both palettes pass the dataviz validator (lightness band,
  // chroma floor, adjacent CVD separation, normal-vision floor, 3:1 contrast).
  // DWA Night is its dark twin on charcoal, same hue per slot.
  const DWA = `/* DWA42 theme: DWA (default, light) */
:root {
  --dwa42-theme-name: "DWA";
  --dwa42-font-family: "Montserrat", Arial, sans-serif;
  --dwa42-title-font-family: "Montserrat", Arial, sans-serif;
  --dwa42-font-size: 13px;
  --dwa42-title-font-size: 16px;
  --dwa42-text-color: #1d1d1b;
  --dwa42-muted-color: #5c5c5a;
  --dwa42-background: #ffffff;
  --dwa42-plot-background: #ffffff;
  --dwa42-grid-color: #ebe9e5;
  --dwa42-palette: #d96f00, #176c44, #8e5ab8, #c4453a, #00908a, #a68400, #c2477f, #5f8a00;
  --dwa42-sequential: #fff3e6, #9a4d00;
  --dwa42-table-header-background: #1d1d1b;
  --dwa42-table-header-color: #ffffff;
  --dwa42-table-border-color: #e5e2dc;
  --dwa42-table-total-background: #fff3e6;
}
`;

  const DWA_NIGHT = `/* DWA42 theme: DWA NIGHT (dark) */
:root {
  --dwa42-theme-name: "DWA Night";
  --dwa42-font-family: "Montserrat", Arial, sans-serif;
  --dwa42-title-font-family: "Montserrat", Arial, sans-serif;
  --dwa42-font-size: 13px;
  --dwa42-title-font-size: 16px;
  --dwa42-text-color: #f5f5f4;
  --dwa42-muted-color: #a8a8a6;
  --dwa42-background: #1c1c1c;
  --dwa42-plot-background: #1c1c1c;
  --dwa42-grid-color: #2e2e2e;
  --dwa42-palette: #e07e00, #1f9a72, #a07fc0, #e0684f, #10a39c, #ab8e18, #d06a95, #6f9e1a;
  --dwa42-sequential: #2b2117, #ffb04c;
  --dwa42-table-header-background: #ff9100;
  --dwa42-table-header-color: #1d1d1b;
  --dwa42-table-border-color: #383838;
  --dwa42-table-total-background: #262626;
}
`;

  const ARCADE = `/* DWA42 theme: ARCADE (retro) */
:root {
  --dwa42-theme-name: "Arcade";
  --dwa42-font-family: "VT323", "Courier New", monospace;
  --dwa42-title-font-family: "Press Start 2P", "VT323", monospace;
  --dwa42-font-size: 19px;
  --dwa42-title-font-size: 12px;
  --dwa42-text-color: #f0efec;
  --dwa42-muted-color: #b9b2dd;
  --dwa42-background: #120b2e;
  --dwa42-plot-background: #120b2e;
  --dwa42-grid-color: #2f2660;
  --dwa42-palette: #3987e5, #d95926, #199e70, #c98500, #d55181, #008300, #9085e9, #e66767;
  --dwa42-sequential: #1d3a6e, #b7d3f6;
  --dwa42-table-header-background: #1f1550;
  --dwa42-table-header-color: #ffd400;
  --dwa42-table-border-color: #33296b;
  --dwa42-table-total-background: #1a1145;
}
`;

  const CORPORATE = `/* DWA42 theme: CORPORATE (light) */
:root {
  --dwa42-theme-name: "Corporate";
  --dwa42-font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --dwa42-title-font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --dwa42-font-size: 13px;
  --dwa42-text-color: #0b0b0b;
  --dwa42-muted-color: #52514e;
  --dwa42-background: #fcfcfb;
  --dwa42-plot-background: #fcfcfb;
  --dwa42-grid-color: #e6e5e0;
  --dwa42-palette: #2a78d6, #eb6834, #1baf7a, #eda100, #e87ba4, #008300, #6250d6, #e34948;
  --dwa42-sequential: #cde2fb, #104281;
  --dwa42-table-header-background: #f0efec;
  --dwa42-table-header-color: #0b0b0b;
  --dwa42-table-border-color: #e6e5e0;
  --dwa42-table-total-background: #f5f4f1;
}
`;

  const PRESETS = { DWA, 'DWA Night': DWA_NIGHT, Corporate: CORPORATE, Arcade: ARCADE };

  /* ----------------------------------------------------------- color utils */

  const probe = document.createElement('canvas').getContext('2d');
  function toRGB(c) {
    if (!c || !CSS.supports('color', c)) return null;
    probe.fillStyle = '#000';
    probe.fillStyle = c;
    const s = probe.fillStyle; // "#rrggbb" or "rgba(r, g, b, a)"
    if (s[0] === '#') return [parseInt(s.slice(1, 3), 16), parseInt(s.slice(3, 5), 16), parseInt(s.slice(5, 7), 16)];
    const m = s.match(/[\d.]+/g);
    return m ? [+m[0], +m[1], +m[2]] : null;
  }
  const hex = (rgb) => '#' + rgb.map((v) => Math.round(v).toString(16).padStart(2, '0')).join('');
  function mix(a, b, t) {
    const A = toRGB(a), B = toRGB(b);
    if (!A || !B) return a;
    return hex(A.map((v, i) => v + (B[i] - v) * t));
  }
  function luminance(c) {
    const rgb = toRGB(c);
    if (!rgb) return 0;
    const l = rgb.map((v) => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); });
    return 0.2126 * l[0] + 0.7152 * l[1] + 0.0722 * l[2];
  }
  /** Readable ink for text drawn on `bg` (used for heat-shaded table cells). */
  function inkOn(bg, dark, light) { return luminance(bg) > 0.38 ? dark : light; }

  /** Split "a, rgb(1,2,3), b" on top-level commas only. */
  function splitList(v) {
    const out = []; let depth = 0, cur = '';
    for (const ch of v) {
      if (ch === '(') depth++;
      if (ch === ')') depth--;
      if (ch === ',' && depth === 0) { out.push(cur.trim()); cur = ''; } else cur += ch;
    }
    if (cur.trim()) out.push(cur.trim());
    return out;
  }
  const unquote = (s) => (s || '').trim().replace(/^["']|["']$/g, '');

  /* --------------------------------------------------------------- parsing */

  const BASE_SELECTORS = /^(:root|html|body|\.dwa42|\.dwa42-theme|\.qx42|\*)$/;

  function parse(cssText) {
    const warnings = [];
    const imports = [];
    // Strip comments first, then pull out @import rules. URLs may contain ';'
    // (Google Fonts: "wght@400;600"), so match the quoted/url() part as a unit.
    const body = cssText
      .replace(/--(?:crossfoot|qx42)-/g, '--dwa42-')
      .replace(/\/\*[\s\S]*?\*\//g, '')
      .replace(/@import\s+(?:url\(\s*(['"]?)([^'")]*)\1\s*\)|(['"])(.*?)\3)[^;]*;/gi, (m, q1, u1, q2, u2) => {
        imports.push(u1 || u2); return '';
      });
    const vars = {};
    const fontFaces = [];
    let sheet;
    try {
      sheet = new CSSStyleSheet();
      sheet.replaceSync(body);
    } catch (e) {
      throw new Error('This CSS could not be read: ' + e.message);
    }
    for (const rule of sheet.cssRules) {
      if (rule instanceof CSSFontFaceRule) { fontFaces.push(rule.cssText); continue; }
      if (!(rule instanceof CSSStyleRule)) continue;
      const base = rule.selectorText.split(',').some((s) => BASE_SELECTORS.test(s.trim()));
      for (let k = 0; k < rule.style.length; k++) {
        const p = rule.style[k];
        if (p.startsWith('--dwa42-') || base) vars[p] = rule.style.getPropertyValue(p).trim();
      }
    }
    const d = resolve({}); // defaults (from DWA) for anything not given
    const get = (...names) => { for (const n of names) if (vars[n]) return vars[n]; return null; };
    const color = (v, fallback, label) => {
      if (!v) return fallback;
      if (toRGB(v)) return v;
      warnings.push('Ignored ' + label.toLowerCase() + ': "' + v + '" is not a color');
      return fallback;
    };

    const t = {};
    t.name = unquote(get('--dwa42-theme-name')) || 'Custom';
    t.fontFamily = get('--dwa42-font-family', 'font-family') || d.fontFamily;
    t.titleFontFamily = get('--dwa42-title-font-family') || t.fontFamily;
    t.fontSize = parseFloat(get('--dwa42-font-size', 'font-size')) || (vars['--dwa42-font-family'] || vars['font-family'] ? 13 : d.fontSize);
    t.titleFontSize = parseFloat(get('--dwa42-title-font-size')) || Math.round(t.fontSize * 1.15);
    t.background = color(get('--dwa42-background', 'background-color', 'background'), d.background, 'BACKGROUND');
    t.text = color(get('--dwa42-text-color', 'color'), luminance(t.background) > 0.4 ? '#0b0b0b' : '#f0efec', 'Text color');
    t.muted = color(get('--dwa42-muted-color'), mix(t.text, t.background, 0.35), 'Muted color');
    t.plotBackground = color(get('--dwa42-plot-background'), t.background, 'Plot background');
    t.grid = color(get('--dwa42-grid-color'), mix(t.background, t.text, 0.14), 'Grid color');

    let palette = [];
    const list = get('--dwa42-palette');
    if (list) palette = splitList(list);
    for (let k = 1; k <= 12; k++) { const c = vars['--dwa42-color-' + k]; if (c) palette[k - 1] = c; }
    palette = palette.filter((c) => {
      if (toRGB(c)) return true;
      warnings.push('Ignored palette color "' + c + '"'); return false;
    });
    if (!palette.length) palette = d.palette;
    if (palette.length > 8) warnings.push('Palette has ' + palette.length + ' colors: only the first 8 are used, the rest fold into "other"');
    t.palette = palette.slice(0, 8);
    t.other = mix(t.background, t.text, 0.45);

    const seq = get('--dwa42-sequential');
    const seqList = seq ? splitList(seq).filter((c) => toRGB(c)) : [];
    t.sequential = seqList.length >= 2 ? seqList : [mix(t.background, t.palette[0], 0.15), t.palette[0]];

    t.tableHeaderBackground = color(get('--dwa42-table-header-background'), mix(t.background, t.text, 0.07), 'Table header background');
    t.tableHeaderText = color(get('--dwa42-table-header-color'), t.text, 'Table header color');
    t.tableBorder = color(get('--dwa42-table-border-color'), t.grid, 'Table border color');
    t.tableTotalBackground = color(get('--dwa42-table-total-background'), mix(t.background, t.text, 0.04), 'Table total background');

    const fontCss = imports.map((u) => '@import url("' + u + '");').join('\n') + '\n' + fontFaces.join('\n');
    return { theme: t, fontCss, warnings };
  }

  // Defaults for anything a custom theme leaves out: the DWA theme's values.
  let DEFAULTS = null;
  function resolve() {
    if (DEFAULTS) return DEFAULTS;
    DEFAULTS = {
      fontFamily: '"Montserrat", Arial, sans-serif', fontSize: 13, background: '#ffffff',
      palette: ['#d96f00', '#176c44', '#8e5ab8', '#c4453a', '#00908a', '#a68400', '#c2477f', '#5f8a00'],
    };
    return DEFAULTS;
  }

  /** Inject the theme's web fonts and expose its values as CSS variables on `el`. */
  function apply(parsed, el) {
    let style = document.getElementById('dwa42-theme-fonts');
    if (!style) { style = document.createElement('style'); style.id = 'dwa42-theme-fonts'; document.head.appendChild(style); }
    style.textContent = parsed.fontCss;
    const t = parsed.theme;
    const s = el.style;
    s.setProperty('--viz-font', t.fontFamily);
    s.setProperty('--viz-title-font', t.titleFontFamily);
    s.setProperty('--viz-font-size', t.fontSize + 'px');
    s.setProperty('--viz-title-size', t.titleFontSize + 'px');
    s.setProperty('--viz-bg', t.background);
    s.setProperty('--viz-text', t.text);
    s.setProperty('--viz-muted', t.muted);
    s.setProperty('--viz-grid', t.grid);
    s.setProperty('--viz-accent', t.palette[0]);
    s.setProperty('--viz-th-bg', t.tableHeaderBackground);
    s.setProperty('--viz-th-text', t.tableHeaderText);
    s.setProperty('--viz-border', t.tableBorder);
    s.setProperty('--viz-total-bg', t.tableTotalBackground);
    // Resolve once fonts are actually usable, so charts measure text correctly.
    const fams = [t.fontFamily, t.titleFontFamily].map((f) => splitList(f)[0]).filter(Boolean);
    return Promise.all(fams.map((f) => document.fonts.load(t.fontSize + 'px ' + f).catch(() => null))).then(() => document.fonts.ready);
  }

  /** Serialize a resolved theme back to a CSS file (used for "download template"). */
  function toCSS(t) {
    return `/* DWA42 visualization theme.
 * Load it with THEME CSS in DWA42. Every variable is optional.
 * Web fonts: add @import url("https://fonts.googleapis.com/...") or @font-face rules at the top.
 */
:root {
  --dwa42-theme-name: "${t.name}";
  --dwa42-font-family: ${t.fontFamily};
  --dwa42-title-font-family: ${t.titleFontFamily};
  --dwa42-font-size: ${t.fontSize}px;
  --dwa42-title-font-size: ${t.titleFontSize}px;
  --dwa42-text-color: ${t.text};
  --dwa42-muted-color: ${t.muted};
  --dwa42-background: ${t.background};
  --dwa42-plot-background: ${t.plotBackground};
  --dwa42-grid-color: ${t.grid};
  /* Categorical colors, in order. Up to 8; more series fold into "Other". */
  --dwa42-palette: ${t.palette.join(', ')};
  /* Low and high ends of the single-hue ramp used by heatmaps and heat cells. */
  --dwa42-sequential: ${t.sequential.join(', ')};
  --dwa42-table-header-background: ${t.tableHeaderBackground};
  --dwa42-table-header-color: ${t.tableHeaderText};
  --dwa42-table-border-color: ${t.tableBorder};
  --dwa42-table-total-background: ${t.tableTotalBackground};
}
`;
  }

  T.Theme = { DWA, DWA_NIGHT, ARCADE, CORPORATE, PRESETS, parse, apply, toCSS, mix, toRGB, luminance, inkOn };
})();
