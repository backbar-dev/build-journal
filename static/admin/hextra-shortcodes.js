/* ===========================================================================
 *  Hextra shortcode buttons for the content editor.
 *
 *  Registers "editor components" so editors insert callouts/cards/etc. with a
 *  button instead of hand-typing {{< ... >}}. Parameters mirror the vendored
 *  theme exactly (themes/hextra/layouts/_shortcodes/*.html).
 *
 *  Fidelity:
 *   - callout / details / badge  → full round-trip (parsed back into the button
 *     when you reopen a page, edited via a form).
 *   - card / cards / steps / tabs → insert + round-trip as a delimited block;
 *     their inner content is edited as raw markdown inside the block (nested
 *     shortcodes are structural and left as text on purpose).
 *
 *  Engine note: this uses the Decap `registerEditorComponent` API. Decap
 *  supports it fully. Sveltia's support for custom editor components has been
 *  limited/evolving — if the buttons don't appear under Sveltia, shortcodes
 *  STILL WORK: editors just type them as raw markdown and they render on the
 *  site as normal. The guard below fails safe with a console note.
 * ========================================================================= */
(function () {
  'use strict';

  var CMS = window.CMS;
  if (!CMS || typeof CMS.registerEditorComponent !== 'function') {
    console.info(
      '[hextra-shortcodes] This CMS build does not expose ' +
        'registerEditorComponent — shortcode buttons are unavailable, but ' +
        'shortcodes still work when typed as raw markdown. (Known Sveltia ' +
        'limitation; verify current support.)'
    );
    return;
  }

  // Parse `key="value"` attribute pairs out of a shortcode opening tag.
  function parseAttrs(str) {
    var attrs = {};
    var re = /(\w+)="([^"]*)"/g;
    var m;
    while ((m = re.exec(str)) !== null) attrs[m[1]] = m[2];
    return attrs;
  }

  // Escape HTML so raw editor text can't break the preview markup.
  function esc(s) {
    return String(s == null ? '' : s)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;');
  }
  // Render the common INLINE Markdown so previews don't show literal **bold**,
  // `code`, links, etc. Not a full parser — Decap can't run Hugo — but it covers
  // what editors use in a callout/step/tab. HTML is escaped first so user text
  // can't inject markup.
  function mdInline(raw) {
    var s = esc(raw);
    s = s.replace(/`([^`]+)`/g, '<code style="background:#f3f5f8;padding:.1em .3em;border-radius:.25em;font-size:.9em;">$1</code>');
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, '<a href="$2">$1</a>');
    s = s.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>');
    s = s.replace(/__([^_\n]+)__/g, '<strong>$1</strong>');
    s = s.replace(/\*([^*\n]+)\*/g, '<em>$1</em>');
    s = s.replace(/(^|[\s(])_([^_\n]+)_(?=$|[\s.,;:!?)])/g, '$1<em>$2</em>');
    return s;
  }
  // Inline Markdown, then blank lines → paragraph breaks and single newlines → <br>.
  function escLines(s) {
    return mdInline(String(s == null ? '' : s).trim())
      .replace(/\n{2,}/g, '<br><br>')
      .replace(/\n/g, '<br>');
  }

  // ---- callout -----------------------------------------------------------
  // {{< callout type="info" >}}...{{< /callout >}}  (type optional; default)
  CMS.registerEditorComponent({
    id: 'callout',
    label: 'Callout box',
    fields: [
      {
        name: 'type',
        label: 'Style',
        widget: 'select',
        default: 'info',
        options: ['default', 'info', 'warning', 'error', 'important'],
      },
      { name: 'body', label: 'Text (markdown allowed)', widget: 'text' },
    ],
    pattern: /{{<\s*callout(?:\s+type="([^"]*)")?\s*>}}\n?([\s\S]*?)\n?{{<\s*\/callout\s*>}}/,
    fromBlock: function (match) {
      return { type: match[1] || 'default', body: match[2] || '' };
    },
    toBlock: function (obj) {
      var type = obj.type && obj.type !== 'default' ? ' type="' + obj.type + '"' : '';
      return '{{< callout' + type + ' >}}\n' + (obj.body || '') + '\n{{< /callout >}}';
    },
    toPreview: function (obj) {
      var colors = {
        default: '#16a34a',
        info: '#3b82f6',
        warning: '#f59e0b',
        error: '#ef4444',
        important: '#a855f7',
      };
      var c = colors[obj.type] || colors.default;
      return (
        '<div style="border-left:4px solid ' + c + ';background:' + c +
        '1a;padding:.6em .9em;border-radius:.375em;margin:.5em 0;">' +
        escLines(obj.body) + '</div>'
      );
    },
  });

  // ---- details (collapsible) --------------------------------------------
  // {{% details title="..." closed="true" %}}...{{% /details %}}  (% delims)
  CMS.registerEditorComponent({
    id: 'details',
    label: 'Collapsible box (details)',
    fields: [
      { name: 'title', label: 'Summary heading', widget: 'string' },
      { name: 'closed', label: 'Start collapsed', widget: 'boolean', default: false, required: false },
      { name: 'body', label: 'Hidden content (markdown allowed)', widget: 'text' },
    ],
    pattern: /{{%\s*details\s+title="([^"]*)"(?:\s+closed="?(true|false)"?)?\s*%}}\n?([\s\S]*?)\n?{{%\s*\/details\s*%}}/,
    fromBlock: function (m) {
      return { title: m[1] || '', closed: m[2] === 'true', body: m[3] || '' };
    },
    toBlock: function (o) {
      var closed = o.closed ? ' closed="true"' : '';
      return '{{% details title="' + (o.title || '') + '"' + closed + ' %}}\n' + (o.body || '') + '\n{{% /details %}}';
    },
    toPreview: function (o) {
      return (
        '<details' + (o.closed ? '' : ' open') +
        ' style="border:1px solid #ddd;border-radius:.4em;padding:.4em .6em;margin:.5em 0;">' +
        '<summary><strong>' + esc(o.title || '') + '</strong></summary>' +
        '<div style="padding-top:.4em;">' + escLines(o.body) + '</div></details>'
      );
    },
  });

  // ---- badge -------------------------------------------------------------
  // {{< badge content="..." color="blue" icon="..." link="..." >}}
  CMS.registerEditorComponent({
    id: 'badge',
    label: 'Badge',
    fields: [
      { name: 'content', label: 'Text', widget: 'string' },
      {
        name: 'color',
        label: 'Colour',
        widget: 'select',
        required: false,
        default: '',
        options: ['', 'blue', 'green', 'red', 'yellow', 'orange', 'purple', 'gray'],
      },
      { name: 'icon', label: 'Icon name (optional)', widget: 'string', required: false },
      { name: 'link', label: 'Link (optional)', widget: 'string', required: false },
    ],
    pattern: /{{<\s*badge\s+([^>]*?)\s*>}}/,
    fromBlock: function (m) {
      var a = parseAttrs(m[1] || '');
      return { content: a.content || '', color: a.color || '', icon: a.icon || '', link: a.link || '' };
    },
    toBlock: function (o) {
      var s = '{{< badge content="' + (o.content || '') + '"';
      if (o.color) s += ' color="' + o.color + '"';
      if (o.icon) s += ' icon="' + o.icon + '"';
      if (o.link) s += ' link="' + o.link + '"';
      return s + ' >}}';
    },
    toPreview: function (o) {
      return (
        '<span style="display:inline-block;border:1px solid #bbb;border-radius:1em;' +
        'padding:.05em .6em;font-size:.8em;">' + (o.content || '') + '</span>'
      );
    },
  });

  // ---- card (single link tile) ------------------------------------------
  // {{< card link="..." title="..." icon="..." subtitle="..." >}}
  // Place cards inside a Cards group (below) to lay them out in a grid.
  CMS.registerEditorComponent({
    id: 'card',
    label: 'Card (single link tile)',
    fields: [
      { name: 'title', label: 'Title', widget: 'string' },
      { name: 'link', label: 'Link (page path or URL)', widget: 'string' },
      { name: 'subtitle', label: 'Subtitle', widget: 'string', required: false },
      { name: 'icon', label: 'Icon name (optional)', widget: 'string', required: false },
    ],
    pattern: /{{<\s*card\s+([\s\S]*?)>}}/,
    fromBlock: function (m) {
      var a = parseAttrs(m[1] || '');
      return { title: a.title || '', link: a.link || '', subtitle: a.subtitle || '', icon: a.icon || '' };
    },
    toBlock: function (o) {
      var s = '{{< card link="' + (o.link || '') + '" title="' + (o.title || '') + '"';
      if (o.icon) s += ' icon="' + o.icon + '"';
      if (o.subtitle) s += ' subtitle="' + o.subtitle + '"';
      return s + ' >}}';
    },
    toPreview: function (o) {
      return (
        '<div style="border:1px solid #ddd;border-radius:.5em;padding:.7em .9em;margin:.3em 0;">' +
        '<strong>' + esc(o.title || '') + '</strong>' +
        (o.subtitle ? '<div style="font-size:.85em;color:#666;">' + mdInline(o.subtitle) + '</div>' : '') +
        '</div>'
      );
    },
  });

  // ---- cards (grid container) -------------------------------------------
  // {{< cards >}} ...card shortcodes... {{< /cards >}}
  // Inner content edited as raw markdown so the individual cards stay intact.
  CMS.registerEditorComponent({
    id: 'cards',
    label: 'Cards group (grid of tiles)',
    fields: [
      { name: 'cols', label: 'Columns', widget: 'number', required: false, value_type: 'int', default: 3 },
      {
        name: 'body',
        label: 'Cards (one {{< card ... >}} per tile)',
        widget: 'text',
        default: '  {{< card link="" title="" icon="" subtitle="" >}}',
      },
    ],
    pattern: /{{<\s*cards(?:\s+cols="?(\d+)"?)?\s*>}}\n?([\s\S]*?)\n?{{<\s*\/cards\s*>}}/,
    fromBlock: function (m) {
      return { cols: m[1] ? parseInt(m[1], 10) : 3, body: m[2] || '' };
    },
    toBlock: function (o) {
      var cols = o.cols && o.cols !== 3 ? ' cols="' + o.cols + '"' : '';
      return '{{< cards' + cols + ' >}}\n' + (o.body || '') + '\n{{< /cards >}}';
    },
    toPreview: function (o) {
      var cols = o.cols && o.cols > 0 ? o.cols : 3;
      var re = /{{<\s*card\s+([\s\S]*?)>}}/g;
      var tiles = '';
      var m;
      while ((m = re.exec(o.body || '')) !== null) {
        var a = parseAttrs(m[1] || '');
        tiles +=
          '<div style="border:1px solid #ddd;border-radius:.5em;padding:.7em .9em;">' +
          '<strong>' + esc(a.title || '(untitled card)') + '</strong>' +
          (a.subtitle ? '<div style="font-size:.85em;color:#666;">' + mdInline(a.subtitle) + '</div>' : '') +
          '</div>';
      }
      if (!tiles) tiles = '<div style="color:#999;">No cards yet — add {{< card … >}} lines.</div>';
      return (
        '<div style="display:grid;grid-template-columns:repeat(' + cols +
        ',minmax(0,1fr));gap:.6em;margin:.3em 0;">' + tiles + '</div>'
      );
    },
  });

  // ---- steps -------------------------------------------------------------
  // {{% steps %}} ### Step ... {{% /steps %}}  (% delims; markdown inside)
  CMS.registerEditorComponent({
    id: 'steps',
    label: 'Numbered steps',
    fields: [
      {
        name: 'body',
        label: 'Steps (use "### Heading" to start each step)',
        widget: 'text',
        default: '\n### First step\n\nWhat to do.\n\n### Second step\n\nWhat to do next.\n',
      },
    ],
    pattern: /{{%\s*steps\s*%}}\n?([\s\S]*?)\n?{{%\s*\/steps\s*%}}/,
    fromBlock: function (m) {
      return { body: m[1] || '' };
    },
    toBlock: function (o) {
      return '{{% steps %}}\n' + (o.body || '') + '\n{{% /steps %}}';
    },
    toPreview: function (o) {
      // Each step starts with a "### Heading" line; the rest is its content.
      var parts = (o.body || '').split(/^###\s+/m).map(function (s) { return s.trim(); }).filter(Boolean);
      var items = parts
        .map(function (p) {
          var nl = p.indexOf('\n');
          var head = nl === -1 ? p : p.slice(0, nl);
          var rest = nl === -1 ? '' : p.slice(nl + 1);
          return (
            '<li style="margin:.4em 0;"><strong>' + esc(head.trim()) + '</strong>' +
            (rest.trim() ? '<div style="color:#444;">' + escLines(rest) + '</div>' : '') +
            '</li>'
          );
        })
        .join('');
      if (!items) items = '<li style="color:#999;">No steps yet — start each with "### Heading".</li>';
      return '<ol style="padding-left:1.4em;margin:.3em 0;">' + items + '</ol>';
    },
  });

  // ---- tabs / tab --------------------------------------------------------
  // {{< tabs >}} {{< tab name="..." >}}...{{< /tab >}} {{< /tabs >}}
  // Inserted as a two-tab skeleton; edited as raw markdown so extra tabs and
  // per-tab content stay intact.
  CMS.registerEditorComponent({
    id: 'tabs',
    label: 'Tabbed panel',
    fields: [
      {
        name: 'body',
        label: 'Tabs (one {{< tab name="..." >}}…{{< /tab >}} per tab)',
        widget: 'text',
        default:
          '\n  {{< tab name="Tab one" >}}\n  Content for the first tab.\n  {{< /tab >}}\n' +
          '  {{< tab name="Tab two" >}}\n  Content for the second tab.\n  {{< /tab >}}\n',
      },
    ],
    pattern: /{{<\s*tabs\s*>}}\n?([\s\S]*?)\n?{{<\s*\/tabs\s*>}}/,
    fromBlock: function (m) {
      return { body: m[1] || '' };
    },
    toBlock: function (o) {
      return '{{< tabs >}}\n' + (o.body || '') + '\n{{< /tabs >}}';
    },
    toPreview: function (o) {
      // Render each {{< tab name="…" >}}…{{< /tab >}} as a labelled section.
      var re = /{{<\s*tab\s+name="([^"]*)"\s*>}}\n?([\s\S]*?)\n?{{<\s*\/tab\s*>}}/g;
      var out = '';
      var m;
      while ((m = re.exec(o.body || '')) !== null) {
        out +=
          '<div style="border:1px solid #e3e8ee;border-radius:.4em;margin:.35em 0;overflow:hidden;">' +
          '<div style="background:#f3f5f8;padding:.3em .7em;font-weight:600;font-size:.9em;">' +
          esc(m[1] || 'Tab') + '</div>' +
          '<div style="padding:.5em .7em;">' + escLines(m[2] || '') + '</div>' +
          '</div>';
      }
      if (!out) out = '<div style="color:#999;">No tabs yet — add {{< tab name="…" >}}…{{< /tab >}}.</div>';
      return out;
    },
  });

  console.info('[hextra-shortcodes] Registered: callout, details, badge, card, cards, steps, tabs.');
})();
