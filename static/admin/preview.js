/* Inject preview.css into Decap's preview iframe so drafts render with the
   site's typography and accent colour. Loaded after decap-cms.js, so the
   global CMS object exists. See preview.css for the (necessary) caveats. */
(function () {
  var CMS = window.CMS || window.DecapCms || window.DecapCMS;
  if (CMS && typeof CMS.registerPreviewStyle === 'function') {
    CMS.registerPreviewStyle('/admin/preview.css');
  }
})();
