(function start() {
if (!document.body) return document.addEventListener('DOMContentLoaded', start);
if (window.__zuNavbarFix) return;
window.__zuNavbarFix = true;

(() => {
  const GAP = 8, MAX = 560, ICON = 40, LEVELS = 4;

  const CSS = `
  html[data-zu-compact] #desk-dock .dock-items>.dock-item{min-width:0!important;flex:0 0 auto!important;white-space:nowrap!important}
  html[data-zu-compact="1"] #desk-dock .dock-items>.dock-item{padding-left:9px!important;padding-right:9px!important}
  html[data-zu-compact="1"] #desk-dock .dock-items{column-gap:2px!important}
  html:is([data-zu-compact="2"],[data-zu-compact="3"],[data-zu-compact="4"]) #desk-dock{padding-left:10px!important;column-gap:4px!important}
  html:is([data-zu-compact="2"],[data-zu-compact="3"],[data-zu-compact="4"]) #desk-dock .dock-logo{margin-right:4px!important}
  html:is([data-zu-compact="2"],[data-zu-compact="3"],[data-zu-compact="4"]) #desk-dock .dock-utilities{display:none!important}
  html:is([data-zu-compact="2"],[data-zu-compact="3"],[data-zu-compact="4"]) #desk-dock .dock-items{column-gap:0!important}
  html:is([data-zu-compact="2"],[data-zu-compact="3"],[data-zu-compact="4"]) #desk-dock #zu-grid{margin-left:0!important}
  html[data-zu-compact="2"] #desk-dock .dock-items>.dock-item{padding-left:6px!important;padding-right:6px!important}
  html[data-zu-compact="3"] #desk-dock .dock-items>.dock-item{padding-left:5px!important;padding-right:5px!important}
  html[data-zu-compact="3"] #desk-dock .dock-item-label{font-size:13px!important}
  html[data-zu-compact="4"] #desk-dock .dock-items>.dock-item{padding-left:4px!important;padding-right:4px!important}
  html[data-zu-compact="4"] #desk-dock .dock-item-label{font-size:12px!important}
  #zu-search[data-zu-size="icon"]{padding:0!important;justify-content:center!important;column-gap:0!important}
  #zu-search[data-zu-size="icon"]>span,#zu-search[data-zu-size="icon"]>kbd,#zu-search[data-zu-size="small"]>kbd{display:none!important}
  #zu-search[data-zu-size="small"]{padding:0 10px!important;column-gap:6px!important}
  #zu-search>span{min-width:0!important;overflow:hidden!important;text-overflow:ellipsis!important;white-space:nowrap!important}
  #zu-search>svg{flex:0 0 auto!important}`;

  let style = document.getElementById('zu-v6-style');
  if (!style) {
    style = document.createElement('style');
    style.id = 'zu-v6-style';
    document.head.appendChild(style);
  }
  style.textContent = CSS;

  const set = (el, prop, val) => {
    if (el.style.getPropertyValue(prop) !== val) el.style.setProperty(prop, val, 'important');
  };

  // Left edge of the right-hand icons (settings, bell, avatar)
  function iconsLeft(dock, search) {
    const bell = document.querySelector('#zu-bell');
    if (!bell || !bell.getBoundingClientRect().width) return null;
    const b = bell.getBoundingClientRect().left;
    let left = b, gearFound = false;
    document.querySelectorAll('body svg, body img, body button').forEach(el => {
      if (dock.contains(el) || search.contains(el) || bell.contains(el)) return;
      const r = el.getBoundingClientRect();
      if (r.width < 10 || r.height < 10 || r.width > 60 || r.top < 0 || r.bottom > 70) return;
      if (r.left < b - 70 || r.left >= b) return;
      if (getComputedStyle(el).visibility === 'hidden') return;
      left = Math.min(left, r.left - 8);
      gearFound = true;
    });
    return gearFound ? left : b - 56;
  }

  function fit() {
    const dock = document.querySelector('#desk-dock');
    const items = dock && dock.querySelector('.dock-items');
    const grid = document.querySelector('#zu-grid');
    const search = document.querySelector('#zu-search');
    if (!items || !grid || !search) return null;
    const iconStart = iconsLeft(dock, search);
    if (iconStart === null) return null;

    ['max-width', 'overflow-x', 'scrollbar-width'].forEach(p => items.style.removeProperty(p));

    // Tighten the menu one step at a time until menu + grid + search icon fit
    const limit = iconStart - GAP * 2 - ICON;
    const root = document.documentElement;
    let level = 0;
    root.removeAttribute('data-zu-compact');
    while (level < LEVELS && grid.getBoundingClientRect().right > limit)
      root.setAttribute('data-zu-compact', String(++level));

    const over = grid.getBoundingClientRect().right - limit;
    if (over > 0) {
      set(items, 'max-width', (items.getBoundingClientRect().width - over) + 'px');
      set(items, 'overflow-x', 'auto');
      set(items, 'scrollbar-width', 'none');
    }

    const menuEnd = grid.getBoundingClientRect().right;
    const space = iconStart - menuEnd - GAP * 2;
    const size = space < 90 ? 'icon' : space < 240 ? 'small' : 'full';
    // Below 240px the search box fills the free space between grid and icons
    const width = space < 240 ? Math.max(ICON, space - 12) : Math.min(MAX, space);
    const left = iconStart - GAP - width;

    if (search.getAttribute('data-zu-size') !== size) search.setAttribute('data-zu-size', size);
    set(search, 'left', left + 'px');
    set(search, 'right', 'auto');
    set(search, 'width', width + 'px');
    set(search, 'min-width', '0px');
    set(search, 'max-width', width + 'px');
    set(search, 'margin', '0px');
    set(search, 'transform', 'none');
    set(search, 'overflow', 'hidden');
    set(search, 'white-space', 'nowrap');
    return { screenW: root.clientWidth, level, menuEnd: Math.round(menuEnd),
             search: size, searchLeft: Math.round(left), iconStart: Math.round(iconStart) };
  }

  let queued = false;
  const schedule = () => {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => { queued = false; fit(); });
  };
  addEventListener('resize', schedule);
  addEventListener('load', schedule);
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true });
  if (document.fonts) document.fonts.ready.then(schedule);

  // Keep the "Search or type a command" box directly under the search bar
  function placePalette() {
    const search = document.querySelector('#zu-search');
    const input = [...document.querySelectorAll('input')]
      .find(i => /type a command/i.test(i.placeholder) && i.getClientRects().length);
    if (!search || !input) return;

    const screenW = document.documentElement.clientWidth;
    let panel = input;
    while (panel.parentElement && panel.parentElement !== document.body &&
           panel.parentElement.offsetWidth < screenW * 0.85) panel = panel.parentElement;

    const s = search.getBoundingClientRect();
    const width = Math.min(Math.max(s.width, 420), screenW - 24);
    const targetLeft = Math.max(12, Math.min(s.left, s.right - width));

    ['transition', 'animation', 'transform', 'translate'].forEach(p => set(panel, p, 'none'));
    set(panel, 'margin', '0px');
    set(panel, 'width', width + 'px');
    set(panel, 'min-width', '0px');
    set(panel, 'max-width', width + 'px');
    if (getComputedStyle(panel).position === 'static') set(panel, 'position', 'relative');

    const p = panel.getBoundingClientRect();
    const dx = targetLeft - p.left, dy = s.bottom + 8 - p.top;
    const cs = getComputedStyle(panel);
    if (Math.abs(dx) > 0.5) {
      set(panel, 'right', 'auto');
      set(panel, 'left', ((parseFloat(cs.left) || 0) + dx) + 'px');
    }
    if (Math.abs(dy) > 0.5) {
      set(panel, 'bottom', 'auto');
      set(panel, 'top', ((parseFloat(cs.top) || 0) + dy) + 'px');
    }
  }
  (function watchPalette() { placePalette(); requestAnimationFrame(watchPalette); })();

  fit();
})();
})();
