/* Custom Decap preview template.

   Default Decap stacks every field (Path, Title, Order, Tags, then the body)
   in one column, so the front matter blends into the content. This renders the
   front matter as a distinct "metadata" card, a divider, then the page body —
   so editors can clearly see what's front matter vs page content.

   Styling lives in preview.css (.site-meta* / .site-body), injected into the
   preview pane by preview.js. Uses the globals the vendored bundle exposes:
   window.h (createElement), window.createClass, and the widgetFor prop. */
(function () {
  var CMS = window.CMS,
    h = window.h,
    createClass = window.createClass;
  if (!CMS || !h || !createClass || typeof CMS.registerPreviewTemplate !== 'function') {
    return;
  }

  function toArray(v) {
    return v && typeof v.toJS === 'function' ? v.toJS() : v || [];
  }

  var Preview = createClass({
    render: function () {
      var data = this.props.entry.get('data');
      var title = data.get('title');
      var linkTitle = data.get('linkTitle');
      var weight = data.get('weight');
      var tags = toArray(data.get('tags'));

      var chips = [];
      if (weight !== undefined && weight !== null && weight !== '') {
        chips.push(h('span', { className: 'site-chip', key: 'w' }, 'order ' + weight));
      }
      if (linkTitle) {
        chips.push(h('span', { className: 'site-chip', key: 'l' }, 'menu: ' + linkTitle));
      }
      tags.forEach(function (t, i) {
        chips.push(h('span', { className: 'site-chip site-chip-tag', key: 't' + i }, t));
      });

      return h(
        'div',
        { className: 'site-preview' },
        h(
          'div',
          { className: 'site-meta' },
          h('div', { className: 'site-meta-label' }, 'Page details'),
          h('h1', { className: 'site-meta-title' }, title || '(untitled)'),
          chips.length ? h('div', { className: 'site-chips' }, chips) : null
        ),
        h('hr', { className: 'site-sep' }),
        h('div', { className: 'site-body' }, this.props.widgetFor('body'))
      );
    },
  });

  // All content-bearing collections share the title/…/body shape.
  ['external-services', 'specialty', 'emr', 'contributing', 'landings', 'site'].forEach(
    function (c) {
      CMS.registerPreviewTemplate(c, Preview);
    }
  );
})();
