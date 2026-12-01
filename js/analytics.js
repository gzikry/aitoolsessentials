/* Conversion events for aitoolsessentials.com.
   The Google tag itself lives in <head> (see scripts/analytics_tag.py).
   This file only records coarse clicks on our own pages.
   Goal names are intent-based, not href-based: deriving them from the raw href
   produced dozens of near-duplicate goals for the same destination (relative vs
   absolute spellings, per-role stack-builder variants) and labelled clicks on
   EXTERNAL vendor /pricing/ links as if they were our own conversion.
   Events carry the goal name only. No href, query string, email, or name. */
(function () {
  var SITE_HOST = 'aitoolsessentials.com';

  // Ordered: first match wins. Each entry maps a destination to ONE stable goal name.
  var DESTINATIONS = [
    { goal: 'pricing',                test: '/pricing/' },
    { goal: 'premium',                test: '/premium' },
    { goal: 'subscribe',              test: '/subscribe/' },
    { goal: 'newsletter',             test: '/newsletter/' },
    // Distinct from stack-audit.js's own stack_audit_started/completed events:
    // this records a click that LEADS to the page (entry intent), not funnel progress.
    { goal: 'stack_audit_entry',      test: '/stack-audit.html' },
    { goal: 'stack_builder',          test: '/stack-builder.html' },
    { goal: 'cost_calculator',        test: '/cost-calculator.html' },
    { goal: 'automation_cost_decoder',test: '/automation-cost-decoder' },
    { goal: 'compare_shortlist',      test: '/compare-shortlist.html' }
  ];

  function isInternal(a) {
    if (a.hasAttribute('data-outbound')) return false;
    var href = a.getAttribute('href') || '';
    if (!href || href.charAt(0) === '#') return false;
    if (href.indexOf('mailto:') === 0 || href.indexOf('tel:') === 0) return false;
    if (/^https?:\/\//i.test(href)) {
      try {
        return new URL(href, location.href).hostname.replace(/^www\./, '') === SITE_HOST;
      } catch (err) {
        return false;
      }
    }
    return true;
  }

  function goalFor(a) {
    if (!isInternal(a)) return null;
    var href = a.getAttribute('href') || '';
    for (var i = 0; i < DESTINATIONS.length; i++) {
      if (href.indexOf(DESTINATIONS[i].test) !== -1) return DESTINATIONS[i].goal;
    }
    return null;
  }

  function onProduction() {
    var host = location.hostname.replace(/^www\./, '');
    return host === SITE_HOST;
  }

  // Cloudflare Web Analytics. Free, unlimited, cookieless. An empty token means
  // DISABLED: no script tag, no third-party request, nothing to disclose.
  // To turn it on: Cloudflare dashboard -> Web Analytics -> Add a site -> hostname
  // -> Manage site, copy the token, paste it here. Steps are in
  // admin/analytics-free-replacement.md.
  var CF_WA = { token: '', version: '2024.11.0' };

  function startCloudflareWebAnalytics() {
    if (!CF_WA.token) return;
    if (window._aitools_cfwa_started) return;
    window._aitools_cfwa_started = true;
    var b = document.createElement('script');
    b.type = 'module';
    b.defer = true;
    b.crossOrigin = 'anonymous';
    b.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    b.setAttribute('data-cf-beacon', JSON.stringify({
      version: CF_WA.version,
      token: CF_WA.token,
      spa: 2
    }));
    document.head.appendChild(b);
  }

  var seen = Object.create(null);

  function trackGoal(goal) {
    if (!goal || seen[goal]) return;
    if (typeof window._aitools_ga_allowed !== 'function' || !window._aitools_ga_allowed()) return;
    if (!onProduction()) return;
    seen[goal] = true;
    if (typeof gtag !== 'function') return;
    gtag('event', 'conversion_' + goal);
  }

  if (onProduction()) {
    startCloudflareWebAnalytics();
    document.addEventListener('click', function (e) {
      var el = e.target.closest && e.target.closest('a[href]');
      if (!el) return;
      trackGoal(goalFor(el));
    }, true);
  }
})();
