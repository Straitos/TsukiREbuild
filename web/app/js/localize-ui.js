// localize-ui.js - Arabic's mirrored menus (lang.js AR; the translators' own code, «أميرة القمر», from their patch for the Windows app): the menus are
// the game's shown as a mirror image (style.css html.ar-ui), their words put in Arabic (strings-ar.js, theirs) and turned back so that they read,
// the pointer's x and Left / Right turned back with them (menuX, menuKey). The dictionary is fetched only where the page is in Arabic.
import { AR, UILANG } from './lang.js';

export const { translateUI } = AR || UILANG === 'ar' ? await import('./strings-ar.js') : { translateUI: (value) => value };
// (only the Arabic edition sets the class: in every other language this is false without looking at the page)
export const arabicUI = () => AR && document.documentElement.classList.contains('ar-ui');
// Convert a physical pointer position to the original menu coordinate system.
export function menuX(clientX, bounds, width = 1920) {
  const value = ((clientX - bounds.left) * width) / (bounds.width || width);
  return arabicUI() ? width - value : value;
}
export function menuKey(event) {
  if (!arabicUI() || !['ArrowLeft', 'ArrowRight'].includes(event.key)) return event;
  const key = event.key === 'ArrowLeft' ? 'ArrowRight' : 'ArrowLeft';
  return new Proxy(event, { get(target, name) {
    if (name === 'key' || name === 'code') return key;
    const value = Reflect.get(target, name, target);
    return typeof value === 'function' ? value.bind(target) : value;
  } });
}
// The UI is reflected as a layout. Counter-reflect glyphs, never the whole atlas.
export function paintMenuText(context, text, x, y, maxWidth) {
  text = translateUI(text);
  const measured = context.measureText(text).width;
  const width = maxWidth ? Math.min(maxWidth, measured) : measured;
  const align = context.textAlign;
  const left = align === 'center' ? x - width / 2 : align === 'right' || align === 'end' ? x - width : x;
  context.save();
  context.translate(2 * left + width, 0); context.scale(-1, 1);
  context.textAlign = 'left'; context.direction = 'rtl';
  if (maxWidth) context.fillText(text, left, y, maxWidth); else context.fillText(text, left, y);
  context.restore();
}

const ROOTS = '#ui, #sysui, .modepanel, #rotate, #touch-back, #touch-hint, #toast';
const CONTENT = '.ar-ink, .glossary-content, .logpage, .confsample, .ch, #text, #choices, script, style';
let installed = false;
export function installArabicUI() {
  if (installed) return;
  installed = true;
  const html = document.documentElement;
  html.lang = 'ar'; html.dir = 'rtl'; html.classList.add('ar-ui');
  document.title = 'أميرة القمر';
  let queued = false;
  const visit = () => {
    queued = false;
    for (const root of document.querySelectorAll(ROOTS)) {
      // Translate text as complete runs, preserving dictionary/control IDs in source.
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      const nodes = [];
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (node.nodeValue.trim() && !node.parentElement?.closest(CONTENT)) nodes.push(node);
      }
      for (const node of nodes) {
        if (!node.isConnected) continue;
        const ink = document.createElement('span'); ink.className = 'ar-ink'; ink.dir = 'auto';
        ink.textContent = translateUI(node.nodeValue); node.replaceWith(ink);
      }
      for (const element of [root, ...root.querySelectorAll('[aria-label], [title]')]) {
        for (const name of ['aria-label', 'title']) {
          const text = element.getAttribute(name);
          if (text && translateUI(text) !== text) element.setAttribute(name, translateUI(text));
        }
      }
    }
  };
  const schedule = () => { if (!queued) { queued = true; queueMicrotask(visit); } };
  new MutationObserver(schedule).observe(document.body, { childList: true, subtree: true, characterData: true,
    attributes: true, attributeFilter: ['aria-label', 'title'] });
  visit();
}
