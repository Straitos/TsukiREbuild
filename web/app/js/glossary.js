// The glossary's 31 KB of terms are fetched only in the Arabic edition, when its config page is first shown (other languages never ask).
let guide = null;
const loadGuide = () => (guide ??= import('./glossary-data.js').then((m) => m.GUIDE_ENTRIES));

const element = (tag, className, text) => {
  const node = document.createElement(tag);
  node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
};

// The globe beside the team's address, drawn as their patch has it (built here: the app writes no markup from text).
const SVG = 'http://www.w3.org/2000/svg';
function globe(size) {
  const svg = document.createElementNS(SVG, 'svg');
  for (const [k, v] of Object.entries({ viewBox: '0 0 24 24', width: size, height: size, fill: 'none', stroke: 'currentColor', 'stroke-width': 2 })) svg.setAttribute(k, v);
  const circle = document.createElementNS(SVG, 'circle');
  for (const [k, v] of Object.entries({ cx: 12, cy: 12, r: 10 })) circle.setAttribute(k, v);
  const path = document.createElementNS(SVG, 'path');
  path.setAttribute('d', 'M2 12h20M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z');
  svg.append(circle, path);
  return svg;
}

export function addGlossaryLink(ui, page, fromTitle) {
  const button = element('button', 'keyslot glossary-link ar-keep', 'دليل المصطلحات');
  button.type = 'button';
  button.confId = 206;
  button.placeY = 1782;
  button.setAttribute('aria-label', 'دليل المصطلحات');
  button.setSelected = selected => button.classList.toggle('sel', selected);
  ui.confWidget(page.widgets, button, 14, 0, () => openGlossary(ui, fromTitle), { sound: 1 });
  loadGuide();

  const creditBadge = element('a', 'keyslot conf-credit-badge ar-keep');
  creditBadge.href = 'https://etrdream.com/';
  creditBadge.target = '_blank';
  creditBadge.rel = 'noopener noreferrer';
  creditBadge.setAttribute('aria-label', 'فريق الحلم المتجدد');
  const icon = element('span', 'conf-credit-x-icon');
  icon.append(globe(18));
  creditBadge.append(icon, element('span', 'conf-credit-title', 'فريق الحلم المتجدد'), element('span', 'conf-credit-dot', '·'),
    element('span', 'conf-credit-user', 'etrdream.com'));
  page.widgets.append(creditBadge);
}

export function openGlossary(ui, fromTitle = false) {
  const page = ui.begin('glossary', { blur: !fromTitle, title: fromTitle ? 'hold' : null });
  page.classList.add('glossary-page');
  ui.menuBackground(page, { settled: true });
  const backdrop = element('div', 'sp glossary-backdrop');
  page.append(backdrop);
  const list = element('div', 'glossary-scroll');
  const content = element('article', 'glossary-content');
  content.dir = 'rtl';
  content.append(element('h1', 'glossary-heading', 'دليل المصطلحات'));
  const creditCard = element('div', 'glossary-credits-card');
  const author = element('span', 'glossary-credits-author', 'تقديم: ');
  author.append(element('strong', '', 'فريق الحلم المتجدد'));
  const link = element('a', 'glossary-credits-link');
  link.href = 'https://etrdream.com/';
  link.target = '_blank';
  link.rel = 'noopener noreferrer';
  link.append(globe(15), element('span', '', 'etrdream.com'));
  const row = element('div', 'glossary-credits-row');
  row.append(author, element('span', 'glossary-credits-pipe', '|'), link);
  creditCard.append(element('div', 'glossary-credits-title', 'مشروع تعريب تسوكيهيمي: أميرة القمر — شذرة من سراب البدر الأزرق'), row);
  content.append(creditCard);
  const definitions = element('dl', 'glossary-entries');
  loadGuide().then((entries) => { for (const entry of entries) {
    const heading = element('dt', 'glossary-term');
    heading.append(element('span', 'glossary-arabic', entry.term));
    const english = element('bdi', 'glossary-original', entry.source === 'Magic / True Magic' ? 'True Magic' : entry.source);
    english.dir = 'ltr';
    heading.append(english);
    definitions.append(heading);
    if (entry.description) definitions.append(element('dd', 'glossary-description', entry.description));
  } });
  content.append(definitions);
  list.append(content);
  page.append(list);
  ui.scrollBar(page, list, () => list.scrollHeight > list.clientHeight + 1);
  ui.touchDrag(list, null, amount => { list.scrollTop += amount; });
  ui.helpBar(page, ['Back', 'Scroll']);
  ui.backFn = () => ui.config('system', fromTitle);
  ui.backSound = 2;
  ui.keyFn = event => {
    if (['F5', 'F11', 'F12'].includes(event.key)) return false;
    if (['Escape', 'Backspace'].includes(event.key)) ui.back();
    else if (event.key === 'ArrowDown') list.scrollTop += 100;
    else if (event.key === 'ArrowUp') list.scrollTop -= 100;
    else if (['PageDown', ' '].includes(event.key)) list.scrollTop += list.clientHeight * .8;
    else if (event.key === 'PageUp') list.scrollTop -= list.clientHeight * .8;
    else if (event.key === 'Home') list.scrollTop = 0;
    else if (event.key === 'End') list.scrollTop = list.scrollHeight;
    return true;
  };
}
