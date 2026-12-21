/* Curăță HTML-ul produs de marked din textele scrise în /admin (markdown).
   marked lasă să treacă HTML brut; aici păstrăm doar etichetele și atributele de care are nevoie
   conținutul site-ului (text, liste, tabele, imagini, figuri) și scoatem orice script, iframe,
   formular, stil sau atribut on…=, precum și linkurile javascript:/data:.
   Se încarcă imediat după assets/marked.umd.js. */
(function () {
  'use strict';
  const m = window.marked;
  if (!m || window.curataHtml) return;

  const ETICHETE = new Set(('p br hr b strong i em u s del ins mark small sub sup code pre kbd abbr ' +
    'a span div blockquote ul ol li dl dt dd h1 h2 h3 h4 h5 h6 ' +
    'table caption thead tbody tfoot tr th td figure figcaption img picture source details summary time').split(' '));
  // eticheta se scoate cu tot conținutul (nu doar „despachetată”)
  const PERICULOASE = new Set('script style iframe frame frameset object embed form input button textarea select option link meta base svg math template noscript audio video canvas'.split(' '));
  const ATR_GLOBALE = new Set(['class', 'id', 'lang', 'title', 'dir']);
  const ATR = {
    a: ['href', 'target', 'rel', 'hreflang'],
    img: ['src', 'srcset', 'sizes', 'alt', 'width', 'height', 'loading', 'decoding'],
    source: ['srcset', 'sizes', 'type', 'media'],
    td: ['colspan', 'rowspan', 'align'], th: ['colspan', 'rowspan', 'align', 'scope'],
    ol: ['start', 'reversed', 'type'], li: ['value'], time: ['datetime'], abbr: ['title'], details: ['open'],
  };
  const URL_OK = (v) => {
    const s = String(v).trim().replace(/[\u0000-\u0020]/g, '').toLowerCase();
    return !/^(javascript|vbscript|data|file):/.test(s);
  };

  function curata(html) {
    const t = document.createElement('template');
    t.innerHTML = html;
    const umbla = (rad) => {
      [...rad.children].forEach((el) => {
        const tag = el.tagName.toLowerCase();
        if (PERICULOASE.has(tag)) { el.remove(); return; }
        if (!ETICHETE.has(tag)) { umbla(el); el.replaceWith(...el.childNodes); return; }
        [...el.attributes].forEach((a) => {
          const n = a.name.toLowerCase();
          const permis = ATR_GLOBALE.has(n) || (ATR[tag] || []).includes(n);
          if (!permis) { el.removeAttribute(a.name); return; }
          if ((n === 'href' || n === 'src') && !URL_OK(a.value)) el.removeAttribute(a.name);
          if (n === 'srcset' && !a.value.split(',').every((p) => URL_OK(p.trim().split(/\s+/)[0] || ''))) el.removeAttribute(a.name);
        });
        if (tag === 'a' && el.getAttribute('target') === '_blank') el.setAttribute('rel', 'noopener');
        umbla(el);
      });
    };
    umbla(t.content);
    // comentariile HTML nu au ce căuta în pagină
    const it = document.createTreeWalker(t.content, NodeFilter.SHOW_COMMENT);
    const com = []; while (it.nextNode()) com.push(it.currentNode);
    com.forEach((c) => c.remove());
    return t.innerHTML;
  }

  // obiectul marked e doar-citire; curățarea se face prin cârligul postprocess (se aplică la parse și parseInline)
  m.use({ hooks: { postprocess: (html) => curata(html) } });
  window.curataHtml = curata;
})();
