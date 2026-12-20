// Count visitors per page with GoatCounter, see https://richelbilderbeek.goatcounter.com
// GoatCounter uses no cookies, so no cookie banner is needed.
// 'document$' is used, so that pages reached by instant navigation are counted too.
(function () {
  var script = document.createElement("script");
  script.async = true;
  script.src = "https://gc.zgo.at/count.js";
  script.dataset.goatcounter = "https://richelbilderbeek.goatcounter.com/count";
  script.dataset.goatcounterSettings = JSON.stringify({ no_onload: true });
  script.onload = function () {
    document$.subscribe(function () {
      window.goatcounter.count({ path: location.pathname + location.search + location.hash });
    });
  };
  document.head.appendChild(script);
})();
