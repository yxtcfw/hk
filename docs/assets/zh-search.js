/* 中文全文检索：读取 MkDocs 生成的 search_index.json，用浏览器原生 Intl.Segmenter 分词。
 * 官方 lunr.zh.js 依赖 Node 的 @node-rs/jieba，浏览器端无法分词，故在 theme.search_index_only=true
 * 下停用 lunr 脚本，由本壳层脚本接管搜索弹窗。README 零改动，零额外依赖。
 */
(function () {
  var INDEX_URL = (typeof base_url !== 'undefined' ? base_url : '.') + '/search/search_index.json';
  var docs = [];
  var ready = false;
  var segmenter = typeof Intl !== 'undefined' && Intl.Segmenter
    ? new Intl.Segmenter('zh', { granularity: 'word' })
    : null;
  var STOP = new Set(['的', '了', '和', '与', '或', '在', '是', '为', '把', '从', '按', '及', '等',
    '这', '那', '你', '我', '他', '们', '上', '下', '中', '也', '要', '就', '都', '而', '对', '将',
    '并', '于', '一个', '可以', '不', '有', '个', '请', '帮']);

  function tokenize(query) {
    var raw = String(query || '').trim().toLowerCase();
    if (!raw) return { primary: [], grams: [] };
    var primary = [];
    if (segmenter) {
      for (var seg of segmenter.segment(raw)) {
        if (!seg.isWordLike) continue;
        var w = seg.segment;
        if (STOP.has(w)) continue;
        if (/^[a-z0-9]+$/.test(w) || w.length >= 2) primary.push(w);
        else if (raw.replace(/[\s\p{P}\p{S}]+/gu, '').length === 1) primary.push(w);
      }
    }
    if (!primary.length) {
      var fallback = raw.replace(/[\s\p{P}\p{S}]+/gu, '');
      if (fallback.length >= 2) primary.push(fallback);
    }
    // 2gram 仅用于打分加权，不作为召回条件
    var clean = raw.replace(/[\s\p{P}\p{S}]+/gu, '');
    var grams = [];
    for (var i = 0; i + 1 < clean.length; i++) grams.push(clean.slice(i, i + 2));
    return { primary: Array.from(new Set(primary)), grams: Array.from(new Set(grams)) };
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, '&amp;').replace(/"/g, '&quot;')
      .replace(/</g, '&lt;').replace(/>/g, '&gt;');
  }

  function joinUrl(base, path) {
    if (path.charAt(0) === '/') return path;
    if (base.charAt(base.length - 1) === '/') return base + path;
    return base + '/' + path;
  }

  function snippet(text, tokens) {
    var lower = String(text || '').toLowerCase();
    var pos = -1;
    for (var i = 0; i < tokens.length && pos < 0; i++) pos = lower.indexOf(tokens[i]);
    var start = pos < 0 ? 0 : Math.max(0, pos - 40);
    var slice = lower.slice(start, start + 180);
    return (start > 0 ? '…' : '') + slice + (start + 180 < lower.length ? '…' : '');
  }

  function search(query) {
    var q = tokenize(query);
    if (!q.primary.length) return [];
    var scored = [];
    var minHits = q.primary.length === 1 ? 1 : Math.ceil(q.primary.length * 0.5);
    for (var i = 0; i < docs.length; i++) {
      var doc = docs[i];
      var title = String(doc.title || '').toLowerCase();
      var text = String(doc.text || '').toLowerCase();
      var score = 0;
      var hits = 0;
      for (var j = 0; j < q.primary.length; j++) {
        var t = q.primary[j];
        var inTitle = title.indexOf(t) >= 0;
        var inText = text.indexOf(t) >= 0;
        if (inTitle || inText) {
          hits++;
          score += (inTitle ? 8 : 0) + (inText ? 3 : 0);
        }
      }
      if (hits < minHits) continue;
      for (var k = 0; k < q.grams.length; k++) {
        if (title.indexOf(q.grams[k]) >= 0) score += 1;
        else if (text.indexOf(q.grams[k]) >= 0) score += 0.5;
      }
      scored.push({ doc: doc, score: score, hits: hits });
    }
    scored.sort(function (a, b) { return b.score - a.score || b.hits - a.hits; });
    return scored.slice(0, 10).map(function (r) {
      return { location: r.doc.location, title: r.doc.title, summary: snippet(r.doc.text, q.primary.concat(q.grams)) };
    });
  }

  function displayResults(results) {
    var box = document.getElementById('mkdocs-search-results');
    if (!box) return;
    var html = '';
    if (results.length) {
      for (var i = 0; i < results.length; i++) {
        var r = results[i];
        html += '<article><h3><a href="' + escapeHtml(joinUrl(typeof base_url !== 'undefined' ? base_url : '.', r.location)) + '">'
          + escapeHtml(r.title) + '</a></h3><p>' + escapeHtml(r.summary) + '</p></article>';
      }
    } else {
      html = '<p>' + escapeHtml(box.getAttribute('data-no-results-text') || '没有搜索到结果') + '</p>';
    }
    box.innerHTML = html;
  }

  function doSearch() {
    if (!ready) return;
    var input = document.getElementById('mkdocs-search-query');
    if (!input) return;
    var q = input.value.trim();
    displayResults(q ? search(q) : []);
  }

  function init() {
    var input = document.getElementById('mkdocs-search-query');
    if (input) {
      input.addEventListener('input', doSearch);
      input.addEventListener('keyup', doSearch);
    }
    var params = new URLSearchParams(window.location.search);
    var q = params.get('q');
    if (q && input) {
      input.value = q;
      doSearch();
    }
  }

  fetch(INDEX_URL).then(function (r) {
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return r.json();
  }).then(function (data) {
    docs = Array.isArray(data.docs) ? data.docs : [];
    ready = true;
    init();
  }).catch(function (e) {
    console.error('zh-search: failed to load index', e);
  });
})();
