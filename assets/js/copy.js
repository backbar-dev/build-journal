/* "Copy the brief": shows each copy button, and copies its brief's text.
   Without JavaScript the buttons stay hidden and the text can be selected. */
(function () {
  "use strict";
  if (!navigator.clipboard) return;
  Array.prototype.forEach.call(document.querySelectorAll("button[data-copy]"), function (b) {
    var src = document.getElementById(b.getAttribute("data-copy"));
    var note = b.parentNode.querySelector(".jr-copied");
    if (!src) return;
    b.hidden = false;
    b.addEventListener("click", function () {
      navigator.clipboard.writeText(src.textContent).then(function () {
        if (note) note.textContent = "The brief has been copied.";
      }, function () {
        if (note) note.textContent = "Your browser did not allow the copy. Select the brief and copy it instead.";
      });
    });
  });
})();
