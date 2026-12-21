/* Giggle's Tech demo runtime: renders a page template with live state. */
(function () {
  'use strict';
  var SVG_NS = 'http://www.w3.org/2000/svg';
  var BOOL = { checked: 1, disabled: 1, selected: 1, hidden: 1, open: 1, required: 1, readonly: 1, multiple: 1 };
  var EVENTS = { onclick: ['click'], onchange: ['change', 'input'], onmouseenter: ['mouseenter'], onmouseleave: ['mouseleave'],
    ontouchstart: ['touchstart'], ontouchend: ['touchend'], oninput: ['input'], onsubmit: ['submit'], onkeydown: ['keydown'] };
  var HOLE = /\{\{\s*([^}]*?)\s*\}\}/g;

  function lookup(path, scope) {
    path = path.trim();
    if (path === 'true') return true;
    if (path === 'false') return false;
    var parts = path.split('.');
    var v;
    for (var i = scope.length - 1; i >= 0; i--) {
      if (scope[i] && Object.prototype.hasOwnProperty.call(scope[i], parts[0])) { v = scope[i][parts[0]]; break; }
    }
    for (var j = 1; j < parts.length && v != null; j++) v = v[parts[j]];
    return v;
  }
  function single(s) { var m = /^\s*\{\{\s*([^}]*?)\s*\}\}\s*$/.exec(s); return m ? m[1] : null; }
  function interp(s, scope) {
    return s.replace(HOLE, function (_, p) { var v = lookup(p, scope); return v == null || v === false ? '' : String(v); });
  }

  function build(node, scope, inSvg, out) {
    if (typeof node === 'string') { out.push(document.createTextNode(node.indexOf('{{') < 0 ? node : interp(node, scope))); return; }
    var tag = node[0], attrs = node[1], kids = node[2];
    if (tag === 'sc-if') {
      var a = attrs.filter(function (x) { return x[0] === 'value'; })[0];
      var p = a && single(a[1]);
      if (p && lookup(p, scope)) kids.forEach(function (k) { build(k, scope, inSvg, out); });
      return;
    }
    if (tag === 'sc-for') {
      var la = attrs.filter(function (x) { return x[0] === 'list'; })[0], aa = attrs.filter(function (x) { return x[0] === 'as'; })[0];
      var list = la ? lookup(single(la[1]), scope) : [];
      var name = aa ? aa[1] : 'item';
      (list || []).forEach(function (item, idx) {
        var s = {}; s[name] = item; s[name + 'Index'] = idx;
        var sc = scope.concat([s]);
        kids.forEach(function (k) { build(k, sc, inSvg, out); });
      });
      return;
    }
    var svg = inSvg || tag === 'svg';
    var el = svg ? document.createElementNS(SVG_NS, tag) : document.createElement(tag);
    var handlers = null;
    for (var i = 0; i < attrs.length; i++) {
      var k = attrs[i][0], v = attrs[i][1], lk = k.toLowerCase();
      if (lk.indexOf('hint-placeholder') === 0) continue;
      var sp = v == null ? null : single(v);
      if (EVENTS[lk]) {
        var fn = sp ? lookup(sp, scope) : null;
        if (typeof fn === 'function') { handlers = handlers || {}; EVENTS[lk].forEach(function (t) { handlers[t] = fn; }); }
        continue;
      }
      if (v == null) { el.setAttribute(k, ''); continue; }
      if (BOOL[lk]) {
        var bv = sp ? lookup(sp, scope) : v;
        if (bv && bv !== 'false') el.setAttribute(k, '');
        el['__' + lk] = !!(bv && bv !== 'false');
        continue;
      }
      if (sp) {
        var val = lookup(sp, scope);
        if (val == null || val === false) continue;
        el.setAttribute(k, val === true ? 'true' : String(val));
      } else el.setAttribute(k, v.indexOf('{{') < 0 ? v : interp(v, scope));
    }
    if (handlers) el.__gt = handlers;
    var children = [];
    kids.forEach(function (c) { build(c, scope, svg && tag !== 'foreignObject', children); });
    children.forEach(function (c) { el.appendChild(c); });
    if (tag === 'select') el.__selectVal = el.getAttribute('value');
    if (tag === 'input' || tag === 'textarea') el.__val = el.getAttribute('value');
    out.push(el);
  }

  function applyProps(el) {
    if (el.nodeType !== 1) return;
    if ('__checked' in el) el.checked = el.__checked;
    if (el.__selectVal != null) el.value = el.__selectVal;
    if (el.__val != null && el.value !== el.__val && document.activeElement !== el) el.value = el.__val;
    for (var c = el.firstChild; c; c = c.nextSibling) applyProps(c);
  }

  window.DCLogic = function DCLogic(props) { this.props = props || {}; this.state = {}; };
  window.DCLogic.prototype.setState = function (p) {
    var upd = typeof p === 'function' ? p(this.state, this.props) : p;
    this.state = Object.assign({}, this.state, upd);
    if (this.__render) this.__render();
  };

  function start() {
    var tplEl = document.getElementById('gt-template');
    var tree = JSON.parse(tplEl.textContent);
    var logicEl = document.getElementById('gt-logic');
    var props = JSON.parse(document.getElementById('gt-props').textContent || '{}');
    var Comp = logicEl ? new Function('DCLogic', logicEl.textContent + '\n;return typeof Component !== "undefined" ? Component : null;')(window.DCLogic) : null;
    var inst = Comp ? new Comp(props) : new window.DCLogic(props);
    if (!inst.state) inst.state = {};
    var root = document.getElementById('gt-root');
    var queued = false;
    function render() {
      var vals = inst.renderVals ? inst.renderVals() : {};
      var frag = document.createElement('div');
      var nodes = [];
      tree.forEach(function (n) { build(n, [vals], false, nodes); });
      nodes.forEach(function (n) { frag.appendChild(n); });
      if (!root.firstChild) { while (frag.firstChild) root.appendChild(frag.firstChild); applyProps(root); return; }
      window.morphdom(root, frag, {
        childrenOnly: true,
        onBeforeElUpdated: function (from, to) {
          from.__gt = to.__gt;
          if ('__checked' in to) from.__checked = to.__checked; else delete from.__checked;
          from.__selectVal = to.__selectVal; from.__val = to.__val;
          if (from.tagName === 'DETAILS' && from.open) to.setAttribute('open', '');
          return true;
        },
        onNodeAdded: function (n) { applyProps(n); return n; }
      });
      applyProps(root);
    }
    inst.__render = function () { if (queued) return; queued = true; requestAnimationFrame(function () { queued = false; render(); }); };
    ['click', 'change', 'input', 'mouseenter', 'mouseleave', 'touchstart', 'touchend', 'submit', 'keydown'].forEach(function (type) {
      root.addEventListener(type, function (e) {
        var direct = type === 'mouseenter' || type === 'mouseleave';
        for (var el = e.target; el && el !== root.parentNode; el = el.parentNode) {
          var h = el.__gt && el.__gt[type];
          if (h) {
            if (type === 'change' && el.__gt.input === h && el.type !== 'checkbox' && el.type !== 'radio' && el.tagName !== 'SELECT') return;
            if (type === 'input' && (el.type === 'checkbox' || el.type === 'radio' || el.tagName === 'SELECT')) return;
            h.call(inst, e); return;
          }
          if (direct) return;
        }
      }, true);
    });
    render();
    if (inst.componentDidMount) inst.componentDidMount();
    window.addEventListener('pagehide', function () { if (inst.componentWillUnmount) inst.componentWillUnmount(); });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();
