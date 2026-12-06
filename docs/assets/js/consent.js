/* Analytics consent: show the banner where consent is required and remember
   the visitor's choice. The snippet in the document head exports
   window.OM_ANALYTICS_CONSENT before this deferred file runs. */
(function () {
  "use strict";

  var banner = document.getElementById("analytics-consent");
  var settings = document.querySelector("[data-cookie-settings]");
  var state = window.OM_ANALYTICS_CONSENT;
  var key = "om-analytics-consent";
  var returnFocus = null;

  if (!banner) {
    return;
  }

  function openBanner(focus) {
    banner.hidden = false;
    if (focus) {
      var first = banner.querySelector("button");
      if (first) {
        first.focus();
      }
    }
  }

  function choose(value) {
    try {
      window.localStorage.setItem(key, value);
    } catch (error) {
      /* A blocked storage API should not break the choice in this page. */
    }
    if (typeof window.gtag === "function") {
      window.gtag("consent", "update", { "analytics_storage": value });
    }
    banner.hidden = true;
    if (returnFocus) {
      returnFocus.focus();
      returnFocus = null;
    }
  }

  banner.addEventListener("click", function (event) {
    var button = event.target.closest("[data-consent]");
    if (button) {
      choose(button.getAttribute("data-consent"));
    }
  });

  if (settings) {
    settings.addEventListener("click", function (event) {
      event.preventDefault();
      try {
        window.localStorage.removeItem(key);
      } catch (error) {
        /* Clearing a blocked storage API has nothing to clear. */
      }
      returnFocus = settings;
      openBanner(true);
    });
  }

  if (state && state.timezoneRequiresConsent && !state.stored) {
    openBanner(false);
  }
})();
