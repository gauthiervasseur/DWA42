/* QX42 - visualization themes loaded from a plain CSS file.
 *
 * A theme is ordinary CSS. QX42 reads custom properties named --qx42-*
 * (from any rule), plus plain font-family / color / background on :root,
 * html, body or .qx42 as fallbacks. Theme files that use the older
 * --crossfoot-* names load too (they are read as --qx42-*). @import and @font-face rules are
 * injected into the page so web fonts load.
 */
(function () {
  'use strict';
  const T = (window.QX42 = window.QX42 || {});

  // Default: the INFINITI theme, from styles/infiniti.css (the Infiniti slide language):
  // navy #020B24 ink, white ground, navy table headers, warm grey totals, Infiniti
  // Brand when installed, else Helvetica Neue / Arial. The categorical palette leads
  // with Infiniti blue and a chromatic taupe (bronze); brand taupe itself reads as
  // grey in charts. Both palettes pass the dataviz validator (lightness band,
  // chroma floor, adjacent CVD separation, normal-vision floor, 3:1 contrast).
  // INFINITI Night is its dark twin on the navy ground, same hue per slot.
  const INFINITI = `/* QX42 theme: INFINITI (default, light) */
:root {
  --qx42-theme-name: "INFINITI";
  --qx42-font-family: "Infiniti Brand", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-title-font-family: "Infiniti Brand", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-font-size: 13px;
  --qx42-title-font-size: 16px;
  --qx42-text-color: #020b24;
  --qx42-muted-color: #5c6170;
  --qx42-background: #ffffff;
  --qx42-plot-background: #ffffff;
  --qx42-grid-color: #e6e3dc;
  --qx42-palette: #2b5ea7, #b07c2e, #c2477f, #6f7d2c, #8e5aa8, #1e8a5e, #3a9bc4, #d0533f;
  --qx42-sequential: #edece8, #041e42;
  --qx42-table-header-background: #020b24;
  --qx42-table-header-color: #ffffff;
  --qx42-table-border-color: #e2ded6;
  --qx42-table-total-background: #f4f2ee;
}
`;

  const INFINITI_NIGHT = `/* QX42 theme: INFINITI NIGHT (dark) */
:root {
  --qx42-theme-name: "INFINITI Night";
  --qx42-font-family: "Infiniti Brand", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-title-font-family: "Infiniti Brand", "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-font-size: 13px;
  --qx42-title-font-size: 16px;
  --qx42-text-color: #f4f2ee;
  --qx42-muted-color: #a9adba;
  --qx42-background: #020b24;
  --qx42-plot-background: #020b24;
  --qx42-grid-color: #1a2440;
  --qx42-palette: #5b8fd6, #b8873f, #d06a95, #8f9c40, #a07fc0, #2f9e6c, #3b98d9, #e0684f;
  --qx42-sequential: #0f1a35, #cfc5b3;
  --qx42-table-header-background: #b0a591;
  --qx42-table-header-color: #020b24;
  --qx42-table-border-color: #1f2a47;
  --qx42-table-total-background: #0c1530;
}
`;

  const ARCADE = `/* QX42 theme: ARCADE (retro) */
:root {
  --qx42-theme-name: "Arcade";
  --qx42-font-family: "VT323", "Courier New", monospace;
  --qx42-title-font-family: "Press Start 2P", "VT323", monospace;
  --qx42-font-size: 19px;
  --qx42-title-font-size: 12px;
  --qx42-text-color: #f0efec;
  --qx42-muted-color: #b9b2dd;
  --qx42-background: #120b2e;
  --qx42-plot-background: #120b2e;
  --qx42-grid-color: #2f2660;
  --qx42-palette: #3987e5, #d95926, #199e70, #c98500, #d55181, #008300, #9085e9, #e66767;
  --qx42-sequential: #1d3a6e, #b7d3f6;
  --qx42-table-header-background: #1f1550;
  --qx42-table-header-color: #ffd400;
  --qx42-table-border-color: #33296b;
  --qx42-table-total-background: #1a1145;
}
`;

  const CORPORATE = `/* QX42 theme: CORPORATE (light) */
:root {
  --qx42-theme-name: "Corporate";
  --qx42-font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-title-font-family: "Helvetica Neue", Helvetica, Arial, sans-serif;
  --qx42-font-size: 13px;
  --qx42-text-color: #0b0b0b;
  --qx42-muted-color: #52514e;
  --qx42-background: #fcfcfb;
  --qx42-plot-background: #fcfcfb;
  --qx42-grid-color: #e6e5e0;
  --qx42-palette: #2a78d6, #eb6834, #1baf7a, #eda100, #e87ba4, #008300, #6250d6, #e34948;
  --qx42-sequential: #cde2fb, #104281;
  --qx42-table-header-background: #f0efec;
  --qx42-table-header-color: #0b0b0b;
  --qx42-table-border-color: #e6e5e0;
  --qx42-table-total-background: #f5f4f1;
}
`;

  const PRESETS = { INFINITI, 'INFINITI Night': INFINITI_NIGHT, Corporate: CORPORATE, Arcade: ARCADE };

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

  const BASE_SELECTORS = /^(:root|html|body|\.qx42|\.qx42-theme|\*)$/;

  function parse(cssText) {
    const warnings = [];
    const imports = [];
    // Strip comments first, then pull out @import rules. URLs may contain ';'
    // (Google Fonts: "wght@400;600"), so match the quoted/url() part as a unit.
    const body = cssText
      .replace(/--crossfoot-/g, '--qx42-')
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
        if (p.startsWith('--qx42-') || base) vars[p] = rule.style.getPropertyValue(p).trim();
      }
    }
    const d = resolve({}); // defaults (from INFINITI) for anything not given
    const get = (...names) => { for (const n of names) if (vars[n]) return vars[n]; return null; };
    const color = (v, fallback, label) => {
      if (!v) return fallback;
      if (toRGB(v)) return v;
      warnings.push('Ignored ' + label.toLowerCase() + ': "' + v + '" is not a color');
      return fallback;
    };

    const t = {};
    t.name = unquote(get('--qx42-theme-name')) || 'Custom';
    t.fontFamily = get('--qx42-font-family', 'font-family') || d.fontFamily;
    t.titleFontFamily = get('--qx42-title-font-family') || t.fontFamily;
    t.fontSize = parseFloat(get('--qx42-font-size', 'font-size')) || (vars['--qx42-font-family'] || vars['font-family'] ? 13 : d.fontSize);
    t.titleFontSize = parseFloat(get('--qx42-title-font-size')) || Math.round(t.fontSize * 1.15);
    t.background = color(get('--qx42-background', 'background-color', 'background'), d.background, 'BACKGROUND');
    t.text = color(get('--qx42-text-color', 'color'), luminance(t.background) > 0.4 ? '#0b0b0b' : '#f0efec', 'Text color');
    t.muted = color(get('--qx42-muted-color'), mix(t.text, t.background, 0.35), 'Muted color');
    t.plotBackground = color(get('--qx42-plot-background'), t.background, 'Plot background');
    t.grid = color(get('--qx42-grid-color'), mix(t.background, t.text, 0.14), 'Grid color');

    let palette = [];
    const list = get('--qx42-palette');
    if (list) palette = splitList(list);
    for (let k = 1; k <= 12; k++) { const c = vars['--qx42-color-' + k]; if (c) palette[k - 1] = c; }
    palette = palette.filter((c) => {
      if (toRGB(c)) return true;
      warnings.push('Ignored palette color "' + c + '"'); return false;
    });
    if (!palette.length) palette = d.palette;
    if (palette.length > 8) warnings.push('Palette has ' + palette.length + ' colors: only the first 8 are used, the rest fold into "other"');
    t.palette = palette.slice(0, 8);
    t.other = mix(t.background, t.text, 0.45);

    const seq = get('--qx42-sequential');
    const seqList = seq ? splitList(seq).filter((c) => toRGB(c)) : [];
    t.sequential = seqList.length >= 2 ? seqList : [mix(t.background, t.palette[0], 0.15), t.palette[0]];

    t.tableHeaderBackground = color(get('--qx42-table-header-background'), mix(t.background, t.text, 0.07), 'Table header background');
    t.tableHeaderText = color(get('--qx42-table-header-color'), t.text, 'Table header color');
    t.tableBorder = color(get('--qx42-table-border-color'), t.grid, 'Table border color');
    t.tableTotalBackground = color(get('--qx42-table-total-background'), mix(t.background, t.text, 0.04), 'Table total background');

    const fontCss = imports.map((u) => '@import url("' + u + '");').join('\n') + '\n' + fontFaces.join('\n');
    return { theme: t, fontCss, warnings };
  }

  // Defaults for anything a custom theme leaves out: the INFINITI theme's values.
  let DEFAULTS = null;
  function resolve() {
    if (DEFAULTS) return DEFAULTS;
    DEFAULTS = {
      fontFamily: '"Infiniti Brand", "Helvetica Neue", Helvetica, Arial, sans-serif', fontSize: 13, background: '#ffffff',
      palette: ['#2b5ea7', '#b07c2e', '#c2477f', '#6f7d2c', '#8e5aa8', '#1e8a5e', '#3a9bc4', '#d0533f'],
    };
    return DEFAULTS;
  }

  /** Inject the theme's web fonts and expose its values as CSS variables on `el`. */
  function apply(parsed, el) {
    let style = document.getElementById('qx42-theme-fonts');
    if (!style) { style = document.createElement('style'); style.id = 'qx42-theme-fonts'; document.head.appendChild(style); }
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
    return `/* QX42 visualization theme.
 * Load it with THEME CSS in QX42. Every variable is optional.
 * Web fonts: add @import url("https://fonts.googleapis.com/...") or @font-face rules at the top.
 */
:root {
  --qx42-theme-name: "${t.name}";
  --qx42-font-family: ${t.fontFamily};
  --qx42-title-font-family: ${t.titleFontFamily};
  --qx42-font-size: ${t.fontSize}px;
  --qx42-title-font-size: ${t.titleFontSize}px;
  --qx42-text-color: ${t.text};
  --qx42-muted-color: ${t.muted};
  --qx42-background: ${t.background};
  --qx42-plot-background: ${t.plotBackground};
  --qx42-grid-color: ${t.grid};
  /* Categorical colors, in order. Up to 8; more series fold into "Other". */
  --qx42-palette: ${t.palette.join(', ')};
  /* Low and high ends of the single-hue ramp used by heatmaps and heat cells. */
  --qx42-sequential: ${t.sequential.join(', ')};
  --qx42-table-header-background: ${t.tableHeaderBackground};
  --qx42-table-header-color: ${t.tableHeaderText};
  --qx42-table-border-color: ${t.tableBorder};
  --qx42-table-total-background: ${t.tableTotalBackground};
}
`;
  }

  T.Theme = { INFINITI, INFINITI_NIGHT, ARCADE, CORPORATE, PRESETS, parse, apply, toCSS, mix, toRGB, luminance, inkOn };
})();
