/* Cookie consent banner: lightweight, no dependencies. */
(function () {
  var KEY = 'aitoolsessentials.cookie_consent.v1';
  function getConsent() {
    try { return localStorage.getItem(KEY); } catch (e) { return null; }
  }
  function setConsent(val) {
    try { localStorage.setItem(KEY, val); } catch (e) {}
  }
  function buildBanner() {
    var banner = document.createElement('div');
    banner.id = 'cookie-banner';
    banner.setAttribute('role', 'dialog');
    banner.setAttribute('aria-label', 'Cookie consent');
    banner.innerHTML = '<div class="cookie-box">' +
      '<span class="cookie-text">Google Analytics runs by default to count visits. Visitors in the EEA, UK and Switzerland are asked first. Decline turns analytics cookies off. A cookieless visit count can still be sent. No advertising cookies. ' +
      '<a href="/legal/privacy.html">Privacy policy</a></span>' +
      '<div class="cookie-actions">' +
      '<button class="button button-blue" id="cookie-accept">Accept</button> ' +
      '<button class="button button-ghost" id="cookie-decline">Decline</button>' +
      '</div></div>';
    return banner;
  }
  function updateAnalytics(choice) {
    if (typeof gtag !== 'function') return;
    if (choice === 'accepted') gtag('consent', 'update', { analytics_storage: 'granted' });
    else if (choice === 'declined') gtag('consent', 'update', { analytics_storage: 'denied' });
  }
  function show() {
    if (getConsent()) return;
    var banner = buildBanner();
    document.body.appendChild(banner);
    document.getElementById('cookie-accept').addEventListener('click', function () {
      setConsent('accepted');
      banner.remove();
      updateAnalytics('accepted');
      if (typeof window._aitools_ga_start === 'function') window._aitools_ga_start();
    });
    document.getElementById('cookie-decline').addEventListener('click', function () {
      setConsent('declined');
      banner.remove();
      updateAnalytics('declined');
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', show);
  } else {
    show();
  }
})();
