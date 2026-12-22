(() => {
  const vw = innerWidth;
  const tiny = [...document.querySelectorAll('body *')].filter(el => {
    if (!el.childNodes.length) return false;
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!hasText) return false;
    const s = getComputedStyle(el);
    return s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.fontSize) < 11;
  }).map(el => ((el.className || el.tagName) + '').slice(0, 32) + ':' + getComputedStyle(el).fontSize);
  const overflowing = [...document.querySelectorAll('body *')].filter(el => {
    const r = el.getBoundingClientRect();
    const s = getComputedStyle(el);
    return s.position !== 'fixed' && r.width > 0 && (r.right > vw + 1 || r.left < -1);
  }).map(el => ((el.className || el.tagName) + '').slice(0, 32) + ':' + Math.round(el.getBoundingClientRect().right));
  const smallTargets = [...document.querySelectorAll('button,a[href],input,select,[role="button"]')].filter(el => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0 && (r.width < 44 || r.height < 44);
  }).length;
  const rules = [...document.styleSheets].flatMap(sheet => {
    try { return Array.from(sheet.cssRules); } catch (err) { return []; }
  }).map(rule => rule.cssText || '');
  const transitionAll = [...document.querySelectorAll('*')].filter(el => {
    const s = getComputedStyle(el);
    return s.transitionProperty === 'all' && s.transitionDuration !== '0s';
  }).length;
  const controls = document.querySelector('[data-audit-controls], .controls, .touch-controls');
  return JSON.stringify({
    viewport: vw + 'x' + innerHeight,
    document: document.documentElement.scrollWidth + 'x' + document.documentElement.scrollHeight,
    horizontalOverflow: document.documentElement.scrollWidth > vw + 1,
    tinyText: [...new Set(tiny)].slice(0, 8),
    overflowing: [...new Set(overflowing)].slice(0, 8),
    smallTargets,
    transitionAll,
    controlsBottom: controls ? Math.round(controls.getBoundingClientRect().bottom) : null,
    controlsVisible: controls ? controls.getBoundingClientRect().bottom <= innerHeight + 1 : null,
    hasFocusVisible: rules.some(t => t.includes(':focus-visible')),
    hasReducedMotion: rules.some(t => t.includes('prefers-reduced-motion')),
  });
})()
