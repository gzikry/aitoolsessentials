/* $79 verified-lane events. Loaded only on pages that link to the checkout.
   Consent matches the head tag: a stored Decline sends nothing. Accept, or
   no stored choice, hands the event to gtag. Consent Mode then denies
   analytics storage in the EEA, UK and Switzerland until Accept, and grants
   it everywhere else. */
(function () {
  var SITE_HOST = 'aitoolsessentials.com';
  var CONSENT_KEY = 'aitoolsessentials.cookie_consent.v1';
  var VERIFIED_LANE_URL = 'https://buy.stripe.com/7sY6oG3Ed2SF7JZ3eD0x205';

  function storedConsent() {
    try { return localStorage.getItem(CONSENT_KEY); }
    catch (err) { return null; }
  }

  function sendLaneEvent(name, params) {
    if (storedConsent() === 'declined' || typeof gtag !== 'function') return;
    if (params) gtag('event', name, params);
    else gtag('event', name);
  }

  function onVerifiedLaneClick(e) {
    var el = e.target.closest && e.target.closest('a[href]');
    if (!el) return;
    var href = el.getAttribute('href') || '';
    if (href.indexOf(VERIFIED_LANE_URL) === -1) return;
    sendLaneEvent('verified_lane_click', {
      page_path: location.pathname,
      placement: el.getAttribute('data-placement') || 'unspecified'
    });
  }

  function sendSubmitSuccess() {
    if (window._aitools_submit_success_sent) return;
    var params;
    try { params = new URLSearchParams(location.search); }
    catch (err) { return; }
    if (params.get('submitted') !== '1') return;
    var form = document.getElementById('tool-submission');
    if (!form || !form.querySelector('.form-success')) return;
    window._aitools_submit_success_sent = true;
    sendLaneEvent('submit_form_success');
  }

  var host = location.hostname.replace(/^www\./, '');
  if (host !== SITE_HOST) return;
  if (window._aitools_verified_lane_init) return;
  window._aitools_verified_lane_init = true;
  document.addEventListener('click', onVerifiedLaneClick, true);
  window._aitools_submit_form_success = sendSubmitSuccess;
  if (document.readyState === 'complete') sendSubmitSuccess();
  else document.addEventListener('DOMContentLoaded', sendSubmitSuccess);
})();
