#!/usr/bin/env node
/**
 * Run the public gtag snippet and the cookie banner in a fake browser.
 * Prints one row per stored choice, plus the Accept and Decline clicks.
 */
"use strict";

const fs = require("fs");
const path = require("path");
const vm = require("vm");
const { execFileSync } = require("child_process");

const ROOT = path.resolve(__dirname, "..");
const SRC = "https://www.googletagmanager.com/gtag/js?id=G-BZS7L3VVQE";
const KEY = "aitoolsessentials.cookie_consent.v1";
const REGIONS = [
  "AT", "BE", "BG", "HR", "CY", "CZ", "DK", "EE", "FI", "FR", "DE", "GR",
  "HU", "IS", "IE", "IT", "LV", "LI", "LT", "LU", "MT", "NL", "NO", "PL",
  "PT", "RO", "SK", "SI", "ES", "SE", "GB", "CH",
];

function snippetSource() {
  const raw = execFileSync(
    "python3",
    ["-c", "import sys; sys.path.insert(0, 'scripts'); from analytics_tag import GA_HEAD_SNIPPET; sys.stdout.write(GA_HEAD_SNIPPET)"],
    { cwd: ROOT, encoding: "utf8" }
  );
  const match = raw.match(/<script>([\s\S]*?)<\/script>/);
  if (!match) throw new Error("head snippet has no inline script");
  return match[1];
}

function callList(dataLayer) {
  return dataLayer.map((entry) => Array.prototype.slice.call(entry));
}

function makeDocument(requests) {
  const nodes = {};
  function makeEl(tag) {
    const el = {
      tagName: tag,
      id: "",
      async: false,
      src: "",
      children: [],
      removed: false,
      listeners: {},
      setAttribute(name, value) {
        if (name === "id") {
          this.id = value;
          nodes[value] = this;
        }
      },
      addEventListener(type, fn) {
        this.listeners[type] = fn;
      },
      appendChild(child) {
        this.children.push(child);
        if (this.tagName === "head" && child.src) requests.push(child.src);
        return child;
      },
      remove() {
        this.removed = true;
      },
    };
    Object.defineProperty(el, "innerHTML", {
      set(html) {
        const ids = [];
        html.replace(/id="([^"]+)"/g, (_, id) => {
          ids.push(id);
          return "";
        });
        ids.forEach((id) => {
          const child = makeEl(id.indexOf("cookie-") === 0 ? "button" : "span");
          child.id = id;
          nodes[id] = child;
          el.children.push(child);
        });
      },
    });
    return el;
  }
  const body = makeEl("body");
  const head = makeEl("head");
  return {
    readyState: "complete",
    body,
    head,
    createElement: makeEl,
    getElementById(id) {
      return nodes[id] || null;
    },
    addEventListener() {},
  };
}

function runSnippet(host, choice) {
  const requests = [];
  const store = {};
  if (choice) store[KEY] = choice;
  const document = makeDocument(requests);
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
      hostname: host,
      origin: "https://" + host,
      pathname: "/pricing/",
      search: "?utm_source=test",
      hash: "#section",
      href: "https://" + host + "/pricing/?utm_source=test#section",
    },
    Date,
  };
  sandbox.window = sandbox;
  sandbox.globalThis = sandbox;
  vm.runInNewContext(snippetSource(), sandbox, { filename: "ga-snippet.js" });
  return { requests, store, sandbox, document };
}

function summarize(label, host, choice) {
  const result = runSnippet(host, choice);
  const calls = callList(result.sandbox.dataLayer || []);
  const defaults = calls.filter((c) => c[0] === "consent" && c[1] === "default");
  const updates = calls.filter((c) => c[0] === "consent" && c[1] === "update");
  const config = calls.find((c) => c[0] === "config");
  const configAt = calls.findIndex((c) => c[0] === "config");
  const defaultAt = defaults.map((row) => calls.indexOf(row));
  const updateAt = updates.map((row) => calls.indexOf(row));
  const defaultsBefore = configAt === -1
    ? defaultAt.length === 2
    : defaultAt.length === 2 && defaultAt.every((i) => i < configAt);
  const updatesBefore = updateAt.every((i) => configAt === -1 || i < configAt);
  const region = defaults[0] && defaults[0][2];
  const global = defaults[1] && defaults[1][2];
  const page = config && config[2] && config[2].page_location;
  const expectedPage = "https://" + host + "/pricing/";
  return {
    label,
    host,
    choice: choice || "none",
    requested: result.requests.includes(SRC),
    requestCount: result.requests.length,
    defaultsBefore,
    updatesBefore,
    regionDenied: !!(region && region.analytics_storage === "denied" && region.ad_storage === "denied" && region.ad_user_data === "denied" && region.ad_personalization === "denied"),
    regionList: region && JSON.stringify(region.region) === JSON.stringify(REGIONS),
    globalGranted: !!(global && global.analytics_storage === "granted" && global.ad_storage === "denied" && global.ad_user_data === "denied" && global.ad_personalization === "denied" && !global.region),
    update: updates.map((row) => row[2] && row[2].analytics_storage).join(",") || "none",
    pageStripped: !config || page === expectedPage,
    adsOff: !!(config && config[2].allow_ad_personalization_signals === false && config[2].allow_google_signals === false),
  };
}

function clickChoice(which) {
  const result = runSnippet("aitoolsessentials.com", null);
  const before = callList(result.sandbox.dataLayer).length;
  const consentJs = fs.readFileSync(path.join(ROOT, "js", "cookie-consent.js"), "utf8");
  vm.runInNewContext(consentJs, result.sandbox, { filename: "cookie-consent.js" });
  const button = result.document.getElementById(which === "accepted" ? "cookie-accept" : "cookie-decline");
  if (!button || typeof button.listeners.click !== "function") {
    throw new Error("missing " + which + " button");
  }
  button.listeners.click();
  const added = callList(result.sandbox.dataLayer).slice(before);
  const updates = added.filter((c) => c[0] === "consent" && c[1] === "update");
  return {
    which,
    stored: result.store[KEY] || "none",
    removed: button.removed || result.document.getElementById("cookie-banner") === null || (result.document.body.children[0] && result.document.body.children[0].removed),
    update: updates.map((row) => row[2] && row[2].analytics_storage).join(",") || "none",
  };
}

function cell(value) {
  return String(value);
}

function main() {
  const rows = [
    summarize("production-none", "aitoolsessentials.com", null),
    summarize("production-accepted", "aitoolsessentials.com", "accepted"),
    summarize("production-declined", "aitoolsessentials.com", "declined"),
    summarize("production-www", "www.aitoolsessentials.com", null),
    summarize("localhost-none", "localhost", null),
    summarize("localhost-accepted", "localhost", "accepted"),
    summarize("localhost-declined", "localhost", "declined"),
    summarize("preview-none", "preview.example", null),
  ];
  const errors = [];
  rows.forEach((row) => {
    const production = row.host === "aitoolsessentials.com" || row.host === "www.aitoolsessentials.com";
    if (row.requested !== production) errors.push(row.label + " request " + row.requested);
    if (!row.defaultsBefore) errors.push(row.label + " defaults not before config");
    if (!row.regionDenied || !row.regionList) errors.push(row.label + " region default");
    if (!row.globalGranted) errors.push(row.label + " global default");
    if (!row.updatesBefore) errors.push(row.label + " update after config");
    if (!row.pageStripped) errors.push(row.label + " page_location");
    if (production && !row.adsOff) errors.push(row.label + " ad personalization");
    const expectedUpdate = row.choice === "accepted" ? "granted" : row.choice === "declined" ? "denied" : "none";
    if (row.update !== expectedUpdate) errors.push(row.label + " update " + row.update);
  });

  const decline = clickChoice("declined");
  const accept = clickChoice("accepted");
  if (decline.stored !== "declined" || decline.update !== "denied") errors.push("decline click " + JSON.stringify(decline));
  if (accept.stored !== "accepted" || accept.update !== "granted") errors.push("accept click " + JSON.stringify(accept));

  console.log("| host | stored choice | gtag.js requested | defaults before config | consent update | page_location stripped |");
  console.log("| --- | --- | --- | --- | --- | --- |");
  rows.forEach((row) => {
    console.log("| " + [
      row.host,
      row.choice,
      row.requested ? "yes" : "no",
      row.defaultsBefore ? "yes" : "no",
      row.update,
      row.pageStripped ? "yes" : "no",
    ].map(cell).join(" | ") + " |");
  });
  console.log("");
  console.log("| click | stored | update issued |");
  console.log("| --- | --- | --- |");
  console.log("| Decline | " + decline.stored + " | " + decline.update + " |");
  console.log("| Accept | " + accept.stored + " | " + accept.update + " |");

  if (errors.length) {
    console.error("consent simulation failed:");
    errors.forEach((err) => console.error("- " + err));
    process.exit(1);
  }
  console.log("consent simulation passed");
}

main();
