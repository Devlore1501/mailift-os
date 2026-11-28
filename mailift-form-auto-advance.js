/* Mailift — auto-avanzamento survey GoHighLevel
   Inserire nel Footer/Body tracking code della pagina che contiene il survey. */
(function () {
  "use strict";

  var formSelector = "#_builder-form";
  var nextButtonSelectors = [
    ".ghl-next-button",
    ".ghl-footer-next",
    ".form-builder--btn-next",
    "button[data-action='next']",
    "button[aria-label='Next']",
    "button[aria-label='Avanti']"
  ].join(",");

  var advancing = false;

  function isVisible(element) {
    return Boolean(element && (element.offsetWidth || element.offsetHeight || element.getClientRects().length));
  }

  function findVisibleNextButton(form) {
    return Array.prototype.find.call(
      form.querySelectorAll(nextButtonSelectors),
      function (button) {
        return isVisible(button) && !button.disabled;
      }
    );
  }

  document.addEventListener("change", function (event) {
    var field = event.target;
    var form = field.closest && field.closest(formSelector);

    if (!form || advancing) return;

    var isSingleChoice = field.matches("input[type='radio'], select:not([multiple])");
    if (!isSingleChoice) return;

    advancing = true;

    /* Piccolo feedback visivo prima di cambiare slide. */
    window.setTimeout(function () {
      var nextButton = findVisibleNextButton(form);

      if (nextButton) nextButton.click();

      advancing = false;
    }, 240);
  });
})();
