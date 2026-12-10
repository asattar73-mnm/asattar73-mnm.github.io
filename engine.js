/* Creations Toolkit engine.js v1.6.0
   Shared by every tool. Contains no user-facing text: every string comes from the JSON block #tool-data.
   Answers stay in memory only; nothing is stored or sent. */
(function (root) {
  'use strict';

  /* ---------- pure helpers (also used by the test harness) ---------- */
  function txt(field, lang) {
    if (field == null) return '';
    if (typeof field === 'string') return field;
    return field[lang] != null ? field[lang] : (field.en != null ? field.en : '');
  }
  function fill(str, vars) {
    return String(str).replace(/\{(\w+)\}/g, function (m, k) { return vars && vars[k] != null ? vars[k] : m; });
  }
  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }
  function pctOf(a, b) { return b ? Math.round(a / b * 100) : 0; }
  function readingKey(met, n) {
    if (met === 0) return 'none';
    if (met === n) return 'full';
    return pctOf(met, n) < 50 ? 'low' : 'mid';
  }

  /* score(): the whole feedback model as one pure function.
     data: the tool data; ticked: object of criterion id -> true. */
  function score(data, ticked) {
    // 1.1.0 (ground branch, merged in 1.5.0): a section with "ground": true is scored on its own, never in the band
    var groundSec = data.sections.filter(function (s) { return s.ground; })[0] || null;
    var sections = data.sections.filter(function (s) { return !s.ground; });
    var all = [], total = 0, met = 0;
    var secStats = sections.map(function (s, si) {
      var m = 0;
      s.criteria.forEach(function (c, ci) {
        var on = !!ticked[c.id];
        if (on) m++;
        all.push({ id: c.id, section: s.id, si: si, ci: ci, weight: c.weight || 1, on: on, tags: c.tags || [] });
      });
      total += s.criteria.length; met += m;
      var n = s.criteria.length;
      return { id: s.id, met: m, n: n, pct: pctOf(m, n), reading: readingKey(m, n) };
    });
    var pct = pctOf(met, total);

    // band: highest band whose min <= pct, then the weak-section cap
    var bands = data.bands.slice().map(function (b, i) { return { min: b.min, i: i }; }).sort(function (a, b) { return a.min - b.min; });
    var band = 0;
    bands.forEach(function (b) { if (pct >= b.min) band = b.i; });
    var capped = null;
    var cap = data.bandCap;
    if (cap && cap.maxBand) {
      var weak = secStats.filter(function (s) { return s.pct < cap.sectionBelow; });
      if (weak.length && band > cap.maxBand - 1) {
        band = cap.maxBand - 1;
        weak.sort(function (a, b) { return a.pct - b.pct; });
        capped = weak[0].id;
      }
    }

    // priorities: weight desc, weakest section first, section order, criterion order
    var secPct = {};
    secStats.forEach(function (s) { secPct[s.id] = s.pct; });
    var open = all.filter(function (c) { return !c.on; });
    open.sort(function (a, b) {
      return (b.weight - a.weight) || (secPct[a.section] - secPct[b.section]) || (a.si - b.si) || (a.ci - b.ci);
    });
    var mode = met === 0 ? 'first' : (open.length === 0 ? 'all' : 'normal');
    var count = (data.priorities && data.priorities.count) || 3;
    var priorities = mode === 'first' ? open.slice(0, 1) : open.slice(0, count);

    var result = {
      total: total, met: met, pct: pct, band: band, capped: capped, mode: mode,
      sections: secStats,
      priorities: priorities.map(function (c) { return c.id; }),
      open: open.map(function (c) { return c.id; })
    };

    // extension 1.1.0 (merged in 1.5.0): ground (conducive when every ground criterion is met)
    if (groundSec) {
      var gItems = groundSec.criteria.map(function (c, ci) { return { id: c.id, ci: ci, weight: c.weight || 1, on: !!ticked[c.id] }; });
      var gm = gItems.filter(function (c) { return c.on; }).length, gn = gItems.length;
      var gOpen = gItems.filter(function (c) { return !c.on; }).sort(function (a, b) { return (b.weight - a.weight) || (a.ci - b.ci); });
      result.ground = { id: groundSec.id, met: gm, n: gn, pct: pctOf(gm, gn), reading: readingKey(gm, gn), conducive: gm === gn, first: gOpen.length ? gOpen[0].id : null };
      var dep = groundSec.dependsOn || {};
      result.deps = {};
      open.forEach(function (c) { if (dep[c.id] && !ticked[dep[c.id]]) result.deps[c.id] = dep[c.id]; });
    }

    // extension: layers (a tag counted across sections)
    var ext = data.extensions || {};
    if (ext.layers) {
      result.layers = ext.layers.map(function (L) {
        var tagged = all.filter(function (c) { return c.tags.indexOf(L.tag) > -1; });
        var m = tagged.filter(function (c) { return c.on; }).length;
        return { id: L.id, met: m, n: tagged.length, pct: pctOf(m, tagged.length), reading: readingKey(m, tagged.length) };
      });
      // 1.1.0: optional layer cap. A layer with capBelow holds the band at bandCap.maxBand - 1, like a weak section.
      if (cap && cap.maxBand) {
        ext.layers.forEach(function (L, i) {
          var Ls = result.layers[i];
          var capTo = L.capTo != null ? L.capTo : cap.maxBand - 1; // 1.5.1: optional per-layer cap level
          if (L.capBelow != null && Ls.n && Ls.pct < L.capBelow && result.band > capTo) {
            result.band = capTo;
            if (!result.capped) { result.capped = L.id; result.cappedLayer = true; }
          }
        });
      }
    }
    // extension: quadrant (two tagged axes, each high when pct >= threshold)
    if (ext.quadrant) {
      var q = ext.quadrant;
      var axis = function (A) {
        var tagged = all.filter(function (c) { return c.tags.indexOf(A.tag) > -1; });
        var m = tagged.filter(function (c) { return c.on; }).length;
        var p = pctOf(m, tagged.length);
        return { met: m, n: tagged.length, pct: p, high: p >= A.threshold };
      };
      var x = axis(q.x), y = axis(q.y);
      result.quadrant = { x: x, y: y, cell: (x.high ? 'h' : 'l') + (y.high ? 'h' : 'l') };
      // 1.5.2: optional quadrant.hhRequires: the top cell keeps its name only when this criterion is ticked; otherwise its "ready" variant is shown
      if (q.hhRequires && result.quadrant.cell === 'hh' && !ticked[q.hhRequires]) result.quadrant.ready = true;
    }
    return result;
  }

  /* ---------- page rendering ---------- */
  function App(data) {
    var lang = (data.meta && data.meta.lang) || 'en';
    var T = function (f) { return txt(f, lang); };
    var L = function (key, vars) { return fill(T(data.labels[key]), vars); };
    var E = function (f) { return esc(T(f)); };
    var full = data.meta.edition === 'full';
    var taste = data.meta.edition === 'taste';  // 1.4.0: the YouTube taste: fixes on the first priority only
    var oneStage = taste && !!data.lockedSections;  // 1.6.0: the taste offers stage 1 only; the rest are shown locked
    var allSecs = data.sections.concat(data.lockedSections || []);
    var ticked = {};
    var shown = false;
    var byId = {}, secById = {};
    data.sections.forEach(function (s) { secById[s.id] = s; s.criteria.forEach(function (c) { byId[c.id] = { c: c, s: s }; }); });
    var refById = {};
    (data.references || []).forEach(function (r) { refById[r.id] = r; });
    var $ = function (id) { return document.getElementById(id); };

    // 1.3.0: optional views (extensions.views). Off when absent: pick() then returns the base field.
    var VX = (data.extensions || {}).views || null;
    var view = VX ? (VX['default'] || VX.options[0].id) : null;
    function pick(obj, key) {
      if (view && obj && obj.views && obj.views[view] && obj.views[view][key] != null) return obj.views[view][key];
      return obj ? obj[key] : undefined;
    }
    function viewOpt() { return VX ? VX.options.filter(function (o) { return o.id === view; })[0] : null; }
    function vtext(key, fallback) { var o = viewOpt(); return (o && o.text && o.text[key] != null) ? o.text[key] : fallback; }
    function pdfHref() { var o = viewOpt(); return (o && o.pdf) || data.hero.pdf; }

    function headline(f) {
      return esc(T(f)).replace(/\{([^}]+)\}/g, '<em>$1</em>');
    }
    function cites(why) {
      if (!why || !why.cite || !why.cite.length) return '';
      return ' (' + why.cite.map(function (id) { return esc(refById[id] ? refById[id].short : id); }).join('; ') + ')';
    }
    function link(href, cls, label, extra) {
      return '<a class="btn ' + cls + '" href="' + esc(href) + '"' + (extra || '') + '>' + label + '</a>';
    }
    function contactButtons(text) {
      var c = data.contact;
      var wa = 'https://wa.me/' + c.whatsapp + (text ? '?text=' + encodeURIComponent(text) : '');
      var mail = 'mailto:' + c.email + (text ? '?subject=' + encodeURIComponent(text) : '');
      return '<div class="btns">' + link(wa, 'btn-gold', L('whatsapp')) + link(mail, 'btn-line', L('emailBtn', { email: c.email })) + '</div>';
    }

    function renderHero() {
      var h = data.hero;
      var letters = allSecs.filter(function (s) { return !s.ground; }).map(function (s) {
        return '<li><b>' + esc(s.letter) + '</b><small>' + E(s.name) + '</small></li>';
      }).join('');
      return '<header class="hero"><div class="wrap">' +
        (h.logo ? '<img class="tool-logo" alt="" width="72" height="72" src="' + esc(h.logo) + '">' : '') +
        '<div class="brandline">' + E(h.brandline) + ' <span>' + E(h.byline) + '</span></div>' +
        '<h1>' + headline(h.headline) + '</h1>' +
        '<p class="lead">' + E(h.lead) + '</p>' +
        '<ul class="letters" aria-label="' + E(h.lettersLabel) + '">' + letters + '</ul>' +
        '<div class="btns">' + (pdfHref() ? link(pdfHref(), 'btn-gold', L('pdfBtn'), ' id="hero-pdf"') : '') + link('#checklist', pdfHref() ? 'btn-line' : 'btn-gold', L(oneStage ? 'tryStage' : 'useOnline')) + link(data.links.youtube, 'btn-line', L('youtube')) + '</div>' +
        '</div></header>';
    }

    function renderOverview() {
      return (data.overview || []).map(function (b, bi) {
        var inner = '';
        if (b.type === 'cards') {
          inner = '<div class="cards">' + allSecs.map(function (s, i) {
            var o = s.overview || {};
            return '<article class="card' + (o.key ? ' key' : '') + (s.ground ? ' ground-card' : '') + '">' +
              (o.tag ? '<span class="tag">' + E(o.tag) + '</span>' : '') +
              '<div class="num">' + E(o.kicker) + '</div>' +
              '<h3><b>' + esc(s.letter) + '</b> ' + E(s.name) + '</h3>' +
              '<p class="q">' + E(s.question) + '</p>' +
              (o.points ? '<ul>' + o.points.map(function (p) { return '<li>' + E(p) + '</li>'; }).join('') + '</ul>' : '') +
              '</article>';
          }).join('') + '</div>';
        } else if (b.type === 'table') {
          inner = '<div class="block">' + (b.blockTitle ? '<h3>' + E(b.blockTitle) + '</h3>' : '') + '<table>' +
            b.rows.map(function (r) { return '<tr><th scope="row">' + E(r.label) + '</th><td>' + E(r.text) + '</td></tr>'; }).join('') + '</table></div>';
        } else if (b.type === 'flow') {
          inner = '<div class="block">' + (b.blockTitle ? '<h3>' + E(b.blockTitle) + '</h3>' : '') +
            '<div class="flow" aria-label="' + E(b.ariaLabel) + '">' + b.steps.map(function (s) { return '<span>' + esc(s) + '</span>'; }).join('<i aria-hidden="true">→</i>') + '</div>' +
            (b.body ? '<p>' + E(b.body) + '</p>' : '') + '</div>';
        } else if (b.type === 'note') {
          inner = '<div class="block">' + (b.blockTitle ? '<h3>' + E(b.blockTitle) + '</h3>' : '') + '<p>' + E(b.body) + '</p></div>';
        }
        return '<section id="overview-' + bi + '"><div class="wrap">' +
          (b.title ? '<h2>' + E(b.title) + '</h2>' : '') + (b.intro ? '<p class="sec-intro">' + E(b.intro) + '</p>' : '') +
          inner + '</div></section>';
      }).join('');
    }

    function renderChecklist() {
      var c = data.checklist;
      var groups = data.sections.map(function (s) {
        return '<fieldset' + (s.ground ? ' class="ground-set"' : '') + ' data-section="' + esc(s.id) + '" aria-describedby="fq-' + esc(s.id) + '"><legend>' + esc(s.letter) + ' · ' + E(s.name) + '</legend><p class="fq" id="fq-' + esc(s.id) + '">' + E(pick(s, 'question')) + '</p>' +
          s.criteria.map(function (cr) {
            return '<div class="item"><input type="checkbox" id="cb-' + esc(cr.id) + '" data-id="' + esc(cr.id) + '">' +
              '<label for="cb-' + esc(cr.id) + '" id="lb-' + esc(cr.id) + '">' + critLabel(cr) + '</label></div>';
          }).join('') + '</fieldset>';
      }).join('') + (data.lockedSections || []).map(function (s) {  // 1.6.0
        return '<fieldset class="locked-set' + (s.ground ? ' ground-set' : '') + '"><legend>' + esc(s.letter) + ' · ' + E(s.name) + '</legend><p class="fq" id="fq-' + esc(s.id) + '">' + E(pick(s, 'question')) + '</p>' +
          '<p class="locked">' + L('stageLocked') + '</p></fieldset>';
      }).join('');
      var switcher = VX ? '<fieldset class="views" id="views"><legend>' + E(VX.label) + '</legend><div class="seg">' +
        VX.options.map(function (o) {
          return '<input type="radio" name="tool-view" id="view-' + esc(o.id) + '" value="' + esc(o.id) + '"' + (o.id === view ? ' checked' : '') + '>' +
            '<label for="view-' + esc(o.id) + '">' + E(o.label) + '</label>';
        }).join('') + '</div>' + (VX.note ? '<p class="vnote">' + E(VX.note) + '</p>' : '') + '</fieldset>' : '';
      var bars = data.sections.map(function (s) {
        return '<div class="bar-row' + (s.ground ? ' ground-row' : '') + '"><b aria-hidden="true">' + esc(s.letter) + '</b><div class="track" aria-hidden="true"><div class="fill" id="bar-' + esc(s.id) + '"></div></div>' +
          '<span id="n-' + esc(s.id) + '">0/' + s.criteria.length + '</span><span class="sr-only">' + E(s.name) + '</span></div>';
      }).join('');
      return '<section id="checklist"><div class="wrap">' +
        '<h2>' + E(c.title) + '</h2><p class="sec-intro">' + E(c.intro) + (pdfHref() ? ' <a href="' + esc(pdfHref()) + '" id="cl-pdf">' + E(c.pdfLink) + '</a>' : '') + '</p>' + switcher +
        '<div class="tool"><form class="groups" id="tool-form" novalidate>' + groups + '</form>' +
        '<aside class="panel" id="panel" aria-label="' + E(vtext('panelTitle', c.panelTitle)) + '"><h3 id="panel-h">' + E(vtext('panelTitle', c.panelTitle)) + '</h3>' +
        '<div class="total" id="total" aria-live="polite"></div>' + (data.sections.some(function (s) { return s.ground; }) ? '<div class="gtotal" id="gtotal"></div>' : '') + '<div class="bars">' + bars + '</div>' +
        '<div class="panel-btns"><button type="button" class="btn btn-gold" id="show-btn">' + L('showResults') + '</button>' +
        '<button type="button" class="btn btn-line" id="reset-btn">' + L('reset') + '</button></div>' +
        '<p class="note">' + L('privacy') + '</p></aside></div></div></section>' +
        '<div class="mbar" id="mbar"><span class="mcount" id="mcount"></span><button type="button" class="btn btn-gold" id="mshow-btn">' + L('showResults') + '</button></div>';
    }

    function critLabel(cr) {
      return (cr.code ? '<span class="code">' + esc(cr.code) + '</span>' : '') + E(pick(cr, 'text'));
    }
    function renderResultsShell() {
      return '<section id="results" hidden><div class="wrap">' +
        '<div class="print-only print-head"><h1>' + L('printTitle', { tool: T(data.meta.name) }) + '</h1><p id="print-view"></p><p id="print-date"></p></div>' +
        '<div class="results-head"><h2 id="results-h" tabindex="-1">' + L('resultsTitle') + '</h2></div>' +
        '<div class="stale" id="stale" hidden><span>' + L('stale') + '</span><button type="button" class="btn btn-plain" id="update-btn">' + L('updateResults') + '</button></div>' +
        '<div id="results-body"></div></div></section>';
    }

    function capLine(r) {
      if (!r.cappedLayer) return L('capNote', { section: T(secById[r.capped].name), limit: data.bandCap.sectionBelow });
      var Ld = data.extensions.layers.filter(function (x) { return x.id === r.capped; })[0];
      return L('capNote', { section: T(Ld.capName || Ld.name), limit: Ld.capBelow });
    }
    function renderResults() {
      var r = score(data, ticked);
      var b = data.bands[r.band];
      var h = '';
      var pv = $('print-view');
      if (pv) pv.textContent = VX ? T(viewOpt().label) : '';
      if (oneStage) {  // 1.6.0: the stage reading only, then the offer of the full tool
        h += '<div class="secrows">' + r.sections.map(function (s) {
          var sec = secById[s.id];
          return '<div class="secrow"><div class="sname">' + esc(sec.letter) + ' · ' + E(sec.name) + '</div>' +
            '<div class="smeter"><div class="track" aria-hidden="true"><div class="fill" style="width:' + s.pct + '%"></div></div><span>' + s.met + '/' + s.n + '</span></div>' +
            '<p class="sread">' + E(pick(sec, 'readings')[s.reading]) + '</p></div>';
        }).join('') + '</div>';
        h += '<div class="enquiry"><p>' + L('tasteOneLine', { tool: T(data.meta.name) }) + '</p>' + contactButtons(L('tasteEnquiryText', { tool: T(data.meta.name) })) + '</div>';
        $('results-body').innerHTML = h;
        return;
      }
      // 1. band
      h += '<div class="band"><div class="pct">' + r.pct + '%</div><div><div class="bname">' + E(pick(b, 'name')) + '</div><p class="bdesc">' + E(pick(b, 'desc')) + '</p></div>' +
        '<p class="bmeta">' + L('bandMeta', { met: r.met, total: r.total }) + '</p>' +
        (r.capped ? '<p class="cap">' + capLine(r) + '</p>' : '') + '</div>';
      // extension: quadrant
      if (r.quadrant) {
        var q = data.extensions.quadrant, cell = q.cells[r.quadrant.cell];
        if (r.quadrant.ready && cell.ready) cell = cell.ready; // 1.5.2
        var order = ['lh', 'hh', 'll', 'hl'];
        h += '<div class="quad"><div class="quad-grid" aria-hidden="true">' + order.map(function (k) { return '<span' + (k === r.quadrant.cell ? ' class="on"' : '') + '></span>'; }).join('') + '</div>' +
          '<div><div class="qkicker">' + E(q.kicker) + '</div><h3>' + E(pick(cell, 'name')) + '</h3><p>' + E(pick(cell, 'desc')) + '</p>' +
          '<p class="bmeta">' + L('quadMeta', { x: T(q.x.name), xm: r.quadrant.x.met, xn: r.quadrant.x.n, y: T(q.y.name), ym: r.quadrant.y.met, yn: r.quadrant.y.n }) + '</p></div></div>';
      }
      // extension 1.1.0 (merged in 1.5.0): ground, reported beside the lenses
      if (r.ground) {
        var gsec = secById[r.ground.id];
        h += '<div class="groundres' + (r.ground.conducive ? ' ok' : '') + '"><div class="gkicker">' + E(gsec.name) + '</div>' +
          '<h3>' + (r.ground.conducive ? L('groundConducive') : L('groundNotYet')) + '</h3>' +
          '<p class="bmeta">' + L('groundMeta', { met: r.ground.met, total: r.ground.n }) + '</p>' +
          '<p class="gread">' + E(pick(gsec, 'readings')[r.ground.reading]) + '</p>';
        if (r.ground.first) {
          var gc = byId[r.ground.first].c, gfx = pick(gc, 'fix'), gwy = pick(gc, 'why');
          h += '<div class="gfirst"><div class="psec">' + L('groundFirst') + '</div><div class="pcrit">' + E(pick(gc, 'text')) + '</div>' +
            (gfx ? '<p class="pfix"><span class="plabel">' + L('whatToDo') + '</span> ' + E(gfx) + '</p>' +
              (gwy && T(gwy) ? '<p class="pwhy"><span class="plabel">' + L('why') + '</span> ' + E(gwy) + cites(gwy) + '</p>' : '')
              : '<p class="pmissing">' + (taste ? L('tasteLocked') : L('fixInFull')) + '</p>') + '</div>';
        }
        h += '<p class="gnote">' + L('groundNote') + '</p></div>';
      }
      // 2. sections
      h += '<h3 class="r-h">' + L('bySection') + '</h3><div class="secrows">' + r.sections.map(function (s) {
        var sec = secById[s.id];
        return '<div class="secrow"><div class="sname">' + esc(sec.letter) + ' · ' + E(sec.name) + '</div>' +
          '<div class="smeter"><div class="track" aria-hidden="true"><div class="fill" style="width:' + s.pct + '%"></div></div><span>' + s.met + '/' + s.n + '</span></div>' +
          '<p class="sread">' + E(pick(sec, 'readings')[s.reading]) + '</p></div>';
      }).join('') + '</div>';
      // extension: layers
      if (r.layers) {
        h += '<div class="secrows">' + r.layers.map(function (Ls, i) {
          var Ld = data.extensions.layers[i];
          return '<div class="secrow"><div class="sname">' + E(Ld.name) + '</div>' +
            '<div class="smeter"><div class="track" aria-hidden="true"><div class="fill" style="width:' + Ls.pct + '%"></div></div><span>' + Ls.met + '/' + Ls.n + '</span></div>' +
            '<p class="sread">' + E(Ld.readings[Ls.reading]) + '</p></div>';
        }).join('') + '</div>';
      }
      // 3. priorities
      if (r.mode === 'all') {
        h += '<h3 class="r-h">' + L('allDoneTitle') + '</h3><div class="done"><p>' + E(vtext('nextLevel', data.nextLevel)) + '</p></div>';
      } else {
        h += '<h3 class="r-h">' + (r.mode === 'first' ? L('firstStepTitle') : L('prioritiesTitle', { n: r.priorities.length })) + '</h3>';
        if (r.mode === 'first') h += '<p class="sec-intro">' + L('firstStepIntro') + '</p>';
        h += '<ol class="prios">' + r.priorities.map(function (id, i) {
          var x = byId[id], c = x.c, fx = pick(c, 'fix'), wy = pick(c, 'why');
          if (taste && i >= ((data.priorities && data.priorities.tasteShowFixes) || 1)) fx = null;
          var body = taste && !fx ? '<p class="pmissing">' + L('tasteLocked') + '</p>' : fx ? '<p class="pfix"><span class="plabel">' + L('whatToDo') + '</span> ' + E(fx) + '</p>' +
            (wy && T(wy) ? '<p class="pwhy"><span class="plabel">' + L('why') + '</span> ' + E(wy) + cites(wy) + '</p>' : '')
            : '<p class="pmissing">' + L('fixInFull') + '</p>';
          var dp = r.deps && r.deps[id] ? '<p class="pdep">' + L('depNote', { ground: T(byId[r.deps[id]].c.short) }) + '</p>' : '';
          return '<li class="prio"><span class="pn" aria-hidden="true">' + (i + 1) + '</span><div class="psec">' + E(x.s.name) + '</div>' +
            '<div class="pcrit">' + E(pick(c, 'text')) + '</div>' + body + dp + '</li>';
        }).join('') + '</ol>';
      }
      // free: enquiry line; full: fix list + download
      if (taste) {
        h += '<div class="enquiry"><p>' + L('tasteLine', { tool: T(data.meta.name) }) + '</p>' + contactButtons(L('tasteEnquiryText', { tool: T(data.meta.name) })) + '</div>';
      } else if (!full) {
        h += '<div class="enquiry"><p>' + L('fullReportLine') + '</p>' + contactButtons(L('enquiryText', { tool: T(data.meta.name) })) + '</div>';
      } else {
        h += '<h3 class="r-h">' + L('fixListTitle') + '</h3>';
        if (r.open.length === 0) {
          h += '<p class="sec-intro">' + L('fixListEmpty') + '</p>';
        } else {
          h += '<div class="fixlist">' + data.sections.map(function (s) {
            var items = s.criteria.filter(function (c) { return !ticked[c.id]; });
            return '<div class="fixgroup"><h4>' + esc(s.letter) + ' · ' + E(s.name) + '</h4>' +
              (items.length ? '<ul>' + items.map(function (c) {
                return '<li><div class="fc">' + E(pick(c, 'text')) + '</div><div class="ff">' + E(pick(c, 'fix')) + '</div></li>';
              }).join('') + '</ul>' : '<p class="empty">' + L('sectionComplete') + '</p>') + '</div>';
          }).join('') + '</div>';
        }
        var tk = [];
        data.sections.forEach(function (s) { s.criteria.forEach(function (c) { if (ticked[c.id]) tk.push(T(pick(c, 'text'))); }); });
        h += '<div class="print-only ticked"><h3 class="r-h">' + L('tickedTitle') + '</h3>' +
          (tk.length ? '<ul>' + tk.map(function (t) { return '<li>' + esc(t) + '</li>'; }).join('') + '</ul>' : '<p>' + L('tickedNone') + '</p>') + '</div>';
        h += '<div class="results-btns btns"><button type="button" class="btn btn-navy" id="download-btn">' + L('download') + '</button></div>' +
          '<p class="sec-intro" id="download-note">' + L('downloadNote') + '</p>';
      }
      $('results-body').innerHTML = h;
      var dl = $('download-btn');
      if (dl) dl.addEventListener('click', function () {
        $('print-date').textContent = L('printedOn', { date: new Date().toLocaleDateString(lang) });
        try { window.print(); } catch (e) {}
      });
      return r;
    }

    function renderFamily() {
      var f = data.family;
      var cards = f.tools.map(function (t) {
        var here = t.id === data.meta.id;
        return '<a href="' + (here ? '#' : esc(t.url)) + '"' + (here ? ' class="here" aria-current="page"' : '') + '><b>' + E(t.name) + '</b><small>' + E(t.blurb) + '</small>' +
          '<span class="aud">' + E(t.audience) + '</span></a>';
      }).join('');
      return '<section id="family"><div class="wrap"><h2>' + E(f.title) + '</h2><p class="sec-intro">' + E(f.intro) + '</p><div class="family">' + cards + '</div></div></section>';
    }

    function renderRelated() {
      var r = data.related;
      var src = r.sourcesUrl || (data.meta.id + '-sources.html');
      return '<section id="related"><div class="wrap"><h2>' + E(r.title) + '</h2><div class="prose related-body">' +
        r.paragraphs.map(function (p) { return '<p>' + E(p) + '</p>'; }).join('') + '</div>' +
        '<div class="btns">' + link(src, 'btn-plain', L('sourcesBtn')) + '</div>' +
        '<p class="sources-note">' + L('sourcesNote') + '</p></div></section>';
    }

    function renderAbout() {
      var a = data.about;
      return '<section id="about"><div class="wrap"><div class="about"><img src="' + a.photo + '" alt="' + E(a.alt) + '" width="400" height="521">' +
        '<div><h2>' + E(a.title) + '</h2><div class="prose about-bio">' + T(a.bio).split(/\n\s*\n/).map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '</div></div></div></div></section>';
    }

    function renderContact() {
      var c = data.contact;
      return '<section class="contact" id="contact"><div class="wrap"><h2>' + E(c.title) + '</h2>' +
        '<p class="prose" style="margin-top:14px">' + E(c.body) + '</p>' + contactButtons('') +
        '<p class="addr">' + L('contactLine', { phone: c.phoneDisplay, email: c.email }) + '</p></div></section>';
    }

    function renderFooter() {
      var links = [{ url: data.links.youtube, name: data.labels.channel }]
        .concat(data.family.tools.filter(function (t) { return t.id !== data.meta.id; }))
        .concat([{ url: data.links.card, name: data.labels.card }]);
      return '<footer><div class="wrap"><span>' + E(data.labels.copyright) + '</span><nav aria-label="' + L('footerNav') + '">' +
        links.map(function (l) { return '<a href="' + esc(l.url) + '">' + E(l.name) + '</a>'; }).join('') + '</nav></div></footer>';
    }

    /* ---------- behaviour ---------- */
    function updateProgress() {
      var r = score(data, ticked);
      r.sections.forEach(function (s) {
        $('bar-' + s.id).style.width = s.pct + '%';
        $('n-' + s.id).textContent = s.met + '/' + s.n;
      });
      var line = L('inPlace', { n: r.met, total: r.total });
      $('total').textContent = line;
      if (r.ground) {
        $('bar-' + r.ground.id).style.width = r.ground.pct + '%';
        $('n-' + r.ground.id).textContent = r.ground.met + '/' + r.ground.n;
        $('gtotal').textContent = L('groundPanel', { n: r.ground.met, total: r.ground.n });
      }
      $('mcount').textContent = line;
    }
    function show() {
      renderResults();
      $('results').hidden = false;
      $('stale').hidden = true;
      shown = true;
      var hd = $('results-h');
      try { hd.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'start' }); } catch (e) { hd.scrollIntoView(); }
      try { hd.focus({ preventScroll: true }); } catch (e) { hd.focus(); }
    }
    function applyView(v) {
      view = v;
      data.sections.forEach(function (s) {
        $('fq-' + s.id).textContent = T(pick(s, 'question'));
        s.criteria.forEach(function (cr) { $('lb-' + cr.id).innerHTML = critLabel(cr); });
      });
      var pt = T(vtext('panelTitle', data.checklist.panelTitle));
      $('panel-h').textContent = pt;
      $('panel').setAttribute('aria-label', pt);
      if ($('hero-pdf')) $('hero-pdf').setAttribute('href', pdfHref());
      if ($('cl-pdf')) $('cl-pdf').setAttribute('href', pdfHref());
      if (shown) { renderResults(); $('stale').hidden = true; }
    }
    var resetArmed = null;
    function reset() {
      var btn = $('reset-btn');
      if (!resetArmed) {
        btn.textContent = L('resetConfirm');
        resetArmed = setTimeout(function () { resetArmed = null; btn.textContent = L('reset'); }, 4000);
        return;
      }
      clearTimeout(resetArmed); resetArmed = null;
      btn.textContent = L('reset');
      ticked = {};
      Array.prototype.forEach.call(document.querySelectorAll('#tool-form input'), function (i) { i.checked = false; });
      $('results').hidden = true; shown = false;
      updateProgress();
      $('tool-form').querySelector('input').focus();
    }

    this.mount = function (el) {
      document.documentElement.lang = lang;
      document.documentElement.dir = (data.meta.dir) || 'ltr';
      el.innerHTML = renderHero() + '<main>' + renderOverview() + renderChecklist() + renderResultsShell() +
        renderFamily() + renderRelated() + renderAbout() + renderContact() + '</main>' + renderFooter();
      document.body.classList.add('has-mbar');
      $('tool-form').addEventListener('submit', function (e) { e.preventDefault(); });
      $('tool-form').addEventListener('change', function (e) {
        var id = e.target.getAttribute('data-id');
        if (!id) return;
        if (e.target.checked) ticked[id] = true; else delete ticked[id];
        updateProgress();
        if (shown) $('stale').hidden = false;
      });
      $('show-btn').addEventListener('click', show);
      $('mshow-btn').addEventListener('click', show);
      $('update-btn').addEventListener('click', show);
      $('reset-btn').addEventListener('click', reset);
      if (VX) $('views').addEventListener('change', function (e) { if (e.target.name === 'tool-view') applyView(e.target.value); });
      updateProgress();
    };
  }

  var Engine = { version: '1.6.0', score: score, txt: txt, fill: fill, esc: esc };
  if (typeof module !== 'undefined' && module.exports) { module.exports = Engine; return; }
  root.CreationsEngine = Engine;
  function boot() {
    var node = document.getElementById('tool-data');
    var app = document.getElementById('app');
    if (!node || !app) return;
    new App(JSON.parse(node.textContent)).mount(app);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', boot); else boot();
})(this);
