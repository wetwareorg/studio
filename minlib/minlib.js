// minlib: eight custom elements, one per MinSet element in wetwareorg/research bio-interface-minlib.
// Data comes from attributes or a child <script type="application/json">. Text is set with textContent only.
const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = String(text); return e; };
const data = (host) => {
  const s = host.querySelector('script[type="application/json"]');
  if (!s) return null;
  try { return JSON.parse(s.textContent); } catch { host._bad = true; return null; }
};
const num = (v) => (v === null || v === '' || isNaN(+v) ? null : +v);

class Base extends HTMLElement {
  connectedCallback() {
    if (this._done) return;
    // Loaded before the markup (a plain <script> in <head>): wait until the JSON children are parsed.
    if (document.readyState === 'loading') { document.addEventListener('DOMContentLoaded', () => this.connectedCallback(), { once: true }); return; }
    this._done = true;
    this._json = data(this);
    this.textContent = '';
    if (this._bad) { this.setAttribute('role', 'alert'); this.append(el('div', 'sm bad', `${this.localName}: data is not valid JSON`)); return; }
    this.render();
  }
  a(name, dflt = '') { return this.getAttribute(name) ?? dflt; }
}

// record: one datum with value, unit, time, source and revision.
class BioRecord extends Base {
  render() {
    this.setAttribute('role', 'group');
    const label = `${this.a('name')} ${this.a('value')} ${this.a('unit')}`.trim();
    this.setAttribute('aria-label', label);
    const top = el('div', 'flex gap-2 center');
    top.append(el('span', 'bold', this.a('name')), el('span', 'mono lg', this.a('value')), el('span', 'mute', this.a('unit')));
    const src = el('div', 'sm mute', `${this.a('time')} · ${this.a('source', 'unsourced')}${this.a('rev') ? ' @' + this.a('rev') : ''}`);
    if (!this.a('source')) src.classList.add('warn');
    this.append(top, src);
  }
}

// timeline: records from several sources on one time axis, in time order, never merged into a summary.
class BioTimeline extends Base {
  render() {
    const at = (r) => { const t = Date.parse(r.time); return isNaN(t) ? null : t; };
    const rows = (this._json || []).slice().sort((x, y) => { const a = at(x), b = at(y); return a !== null && b !== null ? a - b : String(x.time).localeCompare(String(y.time)); });
    const list = el('ol', 'flex col gap-1');
    list.style.cssText = 'list-style:none;margin:0;padding:0';
    list.setAttribute('aria-label', this.a('label', 'timeline'));
    for (const r of rows) {
      const li = el('li', 'flex gap-2 sm');
      li.append(el('span', 'mono mute', r.time), el('span', 'grow', `${r.name} ${r.value ?? ''} ${r.unit ?? ''}`.trim()), el('span', 'mute', r.source || 'unsourced'));
      list.append(li);
    }
    this.append(list);
  }
}

// panel: a fixed set of named slots, each with a state; empty slots stay visible.
class BioPanel extends Base {
  render() {
    const slots = this._json || [];
    const g = el('div', 'grid cols-3 gap-2');
    g.setAttribute('role', 'list');
    g.setAttribute('aria-label', this.a('label', 'panel'));
    for (const s of slots) {
      const c = el('div', 'border rounded p-2');
      c.setAttribute('role', 'listitem');
      const state = s.state || 'no data';
      c.append(el('div', 'sm', s.name), el('div', `sm ${{ ok: 'ok', watch: 'warn', flag: 'bad' }[state] || 'mute'}`, state));
      if (s.marker) c.append(el('div', 'sm mono mute', s.marker));
      g.append(c);
    }
    this.append(g);
  }
}

// range: one value against the population reference and the person's own baseline.
class BioRange extends Base {
  render() {
    const pair = (a, b) => (a !== null && b !== null && a > b ? [b, a] : [a, b]);
    const v = num(this.a('value'));
    const [lo, hi] = pair(num(this.a('ref-low')), num(this.a('ref-high')));
    const [blo, bhi] = pair(num(this.a('base-low')), num(this.a('base-high')));
    const known = [v, lo, hi, blo, bhi].filter((x) => x !== null);
    const min = known.length ? Math.min(...known) : 0, max = known.length ? Math.max(...known) : 1;
    const pct = (x) => `${((x - min) / (max - min || 1)) * 92 + 4}%`;
    const bar = el('div', 'rounded');
    bar.style.cssText = 'position:relative;height:14px;background:var(--line)';
    const band = (a, b, style) => { if (a === null || b === null) return; const d = el('div'); d.style.cssText = `position:absolute;left:${pct(a)};width:calc(${pct(b)} - ${pct(a)});${style}`; bar.append(d); };
    band(lo, hi, 'top:0;bottom:0;background:var(--mute);opacity:.5');
    band(blo, bhi, 'top:3px;bottom:3px;border:2px dashed var(--acc)');
    if (v !== null) { const d = el('div'); d.style.cssText = `position:absolute;top:-3px;bottom:-3px;width:3px;left:${pct(v)};background:var(--fg)`; bar.append(d); }
    const outside = (a, b) => (a !== null && v < a) || (b !== null && v > b);
    const bounded = [lo, hi, blo, bhi].some((x) => x !== null);
    const out = v === null ? 'no value' : !bounded ? 'no range given' : outside(lo, hi) ? 'outside reference' : outside(blo, bhi) ? 'outside own baseline' : 'within range';
    bar.setAttribute('role', 'img');
    bar.setAttribute('aria-label', `${this.a('name')} ${v ?? ''} ${this.a('unit')}: ${out}; reference ${lo ?? '?'}–${hi ?? '?'}, baseline ${blo ?? '?'}–${bhi ?? '?'}`);
    this.append(el('div', 'flex gap-2 sm', `${this.a('name')} · ${out}`), bar, el('div', 'sm mute', `▮ reference ${lo ?? '?'}–${hi ?? '?'} · ┆ own baseline (dashed) ${blo ?? '?'}–${bhi ?? '?'} ${this.a('unit')}`));
  }
}

// forecast: a model output, always labelled with its model, revision and interval; optional intervention for a what-if.
class BioForecast extends Base {
  render() {
    const model = this.a('model');
    const box = el('div', 'border rounded p-2');
    box.append(el('div', 'sm warn', `model output${model ? '' : ' (no model named)'}`));
    const line = `${this.a('name')}: ${this.a('value')} ${this.a('unit')} [${this.a('low', '?')}–${this.a('high', '?')}] at ${this.a('horizon', '?')}`;
    box.append(el('div', 'mono', line));
    if (this.a('intervention')) box.append(el('div', 'sm', `if ${this.a('intervention')}`));
    box.append(el('div', 'sm mute', `${model || 'unknown model'}${this.a('rev') ? ' @' + this.a('rev') : ''}`));
    this.append(box);
  }
}

// scale: where the view sits from molecule to body; one level is current.
class BioScale extends Base {
  render() {
    const levels = this.a('levels', 'molecule,cell,tissue,organ,body').split(',').map((l) => l.trim()).filter(Boolean);
    const nav = el('nav', 'flex gap-1 wrap sm');
    nav.setAttribute('aria-label', 'scale');
    const select = (cur) => { for (const b of nav.children) { const on = b.textContent === cur; b.classList.toggle('bold', on); if (on) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); } };
    for (const l of levels) {
      const b = el('button', 'border rounded p-2 sm', l);
      b.type = 'button';
      b.style.cssText = 'background:none;color:inherit;cursor:pointer';
      b.addEventListener('click', () => { select(l); this.setAttribute('current', l); this.dispatchEvent(new CustomEvent('scale', { detail: l, bubbles: true })); });
      nav.append(b);
    }
    select(this.a('current', levels[0]));
    this.append(nav);
  }
}

// disclose: what was not checked, and the research-only scope. Always visible.
class BioDisclose extends Base {
  render() {
    this.setAttribute('role', 'note');
    this.append(el('div', 'sm mute', `Research and education only; not medical advice.${this.a('unchecked') ? ' Not checked: ' + this.a('unchecked') + '.' : ''}`));
  }
}

// consent: who may see the record, granted by the person; nothing is shared unless listed.
class BioConsent extends Base {
  render() {
    const scopes = this._json || [];
    const box = el('div', 'sm');
    box.setAttribute('role', 'note');
    box.append(el('div', 'bold', 'Shared with'));
    if (!scopes.length) box.append(el('div', 'mute', 'no one'));
    for (const s of scopes) box.append(el('div', '', `${s.who}: ${s.what}${s.until ? ' until ' + s.until : ''}`));
    this.append(box);
  }
}

const ELEMENTS = { 'bio-record': BioRecord, 'bio-timeline': BioTimeline, 'bio-panel': BioPanel, 'bio-range': BioRange, 'bio-forecast': BioForecast, 'bio-scale': BioScale, 'bio-disclose': BioDisclose, 'bio-consent': BioConsent };
for (const [name, cls] of Object.entries(ELEMENTS)) if (!customElements.get(name)) customElements.define(name, cls);
