#!/usr/bin/env node
/**
 * The $79 lane events follow the cookie banner.
 * A stored Decline does not send them. Accept, and no stored choice, hand
 * the event to gtag. Consent Mode in the head tag then denies analytics
 * storage in the EEA, UK and Switzerland until Accept, and grants it
 * everywhere else.
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");

const ROOT = path.resolve(__dirname, "..");
const KEY = "aitoolsessentials.cookie_consent.v1";
const LANE = "https://buy.stripe.com/7sY6oG3Ed2SF7JZ3eD0x205";

function boot(options) {
  const dataLayer = [];
  const listeners = {};
  const store = {};
  if (options.choice) store[KEY] = options.choice;
  const form = {
    querySelector(sel) {
      if (sel === ".form-success" && options.success) return { ok: true };
      return null;
    },
  };
  const document = {
    readyState: options.readyState || "interactive",
    getElementById(id) {
      if (id === "tool-submission" && options.hasForm !== false) return form;
      return null;
    },
    addEventListener(type, fn) {
      (listeners[type] = listeners[type] || []).push(fn);
    },
  };
  const sandbox = {
    document,
    localStorage: {
      getItem(key) {
        return Object.prototype.hasOwnProperty.call(store, key) ? store[key] : null;
      },
      setItem(key, value) {
        store[key] = String(value);
      },
    },
    location: {
      hostname: options.host || "aitoolsessentials.com",
      pathname: options.pathname || "/submit-tool.html",
      search: options.search || "",
    },
    URLSearchParams,
    Set,
    gtag() {
      dataLayer.push(Array.prototype.slice.call(arguments));
    },
  };
  sandbox.window = sandbox;
  vm.runInNewContext(
    fs.readFileSync(path.join(ROOT, "js", "verified-lane.js"), "utf8"),
    sandbox,
    { filename: "analytics.js" }
  );
  return {
    dataLayer,
    fire(type, event) {
      (listeners[type] || []).forEach((fn) => fn(event));
    },
  };
}

function click(href, placement) {
  const link = {
    getAttribute(name) {
      if (name === "href") return href;
      if (name === "data-placement") return placement == null ? null : placement;
      return null;
    },
    hasAttribute(name) {
      return name === "href" || (name === "data-placement" && placement != null);
    },
  };
  return {
    target: {
      closest(sel) {
        return sel === "a[href]" ? link : null;
      },
    },
  };
}

function named(dataLayer, name) {
  return dataLayer.filter((row) => row[0] === "event" && row[1] === name);
}

function fail(errors) {
  console.error("verified lane events failed:");
  errors.forEach((err) => console.error("- " + err));
  process.exit(1);
}

function main() {
  const errors = [];

  const accepted = boot({ choice: "accepted", pathname: "/submit/" });
  accepted.fire("click", click(LANE, "submit-form"));
  accepted.fire("click", click(LANE, "submit-form"));
  const clicks = named(accepted.dataLayer, "verified_lane_click");
  if (clicks.length !== 2) errors.push("accepted click count " + clicks.length);
  const params = clicks[0] && clicks[0][2];
  if (!params || params.page_path !== "/submit/" || params.placement !== "submit-form") {
    errors.push("accepted params " + JSON.stringify(params));
  }
  accepted.fire("click", click("https://buy.stripe.com/cNi00ideNbpb8O32az0x204", "submit-form"));
  if (named(accepted.dataLayer, "verified_lane_click").length !== 2) {
    errors.push("a different Stripe link was counted as the $79 lane");
  }

  const declined = boot({ choice: "declined", search: "?submitted=1", success: true });
  declined.fire("click", click(LANE, "submit-success"));
  declined.fire("DOMContentLoaded");
  if (named(declined.dataLayer, "verified_lane_click").length !== 0) {
    errors.push("declined still sent verified_lane_click");
  }
  if (named(declined.dataLayer, "submit_form_success").length !== 0) {
    errors.push("declined still sent submit_form_success");
  }

  const unset = boot({ choice: null, pathname: "/founders/" });
  unset.fire("click", click(LANE, "founders-verified"));
  const unsetClicks = named(unset.dataLayer, "verified_lane_click");
  if (unsetClicks.length !== 1 || unsetClicks[0][2].placement !== "founders-verified") {
    errors.push("no stored choice should still hand the event to gtag");
  }
  if (unsetClicks[0] && unsetClicks[0][2].page_path !== "/founders/") {
    errors.push("page_path " + JSON.stringify(unsetClicks[0] && unsetClicks[0][2]));
  }

  const missing = boot({ choice: "accepted" });
  missing.fire("click", click(LANE, null));
  const missingParams = named(missing.dataLayer, "verified_lane_click")[0];
  if (!missingParams || missingParams[2].placement !== "unspecified") {
    errors.push("missing placement " + JSON.stringify(missingParams && missingParams[2]));
  }

  const success = boot({
    choice: "accepted",
    search: "?submitted=1",
    success: true,
    pathname: "/submit-tool.html",
  });
  success.fire("DOMContentLoaded");
  success.fire("DOMContentLoaded");
  const successes = named(success.dataLayer, "submit_form_success");
  if (successes.length !== 1) errors.push("success count " + successes.length);
  if (successes[0] && successes[0].length !== 2) {
    errors.push("submit_form_success should not add parameters");
  }

  const quiet = boot({ choice: "accepted", search: "?submitted=1", success: false });
  quiet.fire("DOMContentLoaded");
  if (named(quiet.dataLayer, "submit_form_success").length !== 0) {
    errors.push("success event fired before the free-queue message");
  }

  const preview = boot({ host: "preview.example", choice: "accepted" });
  preview.fire("click", click(LANE, "submit-form"));
  if (preview.dataLayer.length !== 0) errors.push("preview host sent an event");

  const www = boot({ host: "www.aitoolsessentials.com", choice: "accepted", pathname: "/sponsor/" });
  www.fire("click", click(LANE, "sponsor-verified"));
  const wwwClick = named(www.dataLayer, "verified_lane_click")[0];
  if (!wwwClick || wwwClick[2].placement !== "sponsor-verified" || wwwClick[2].page_path !== "/sponsor/") {
    errors.push("www click " + JSON.stringify(wwwClick));
  }

  if (errors.length) fail(errors);
  console.log("verified lane events passed");
}

main();
