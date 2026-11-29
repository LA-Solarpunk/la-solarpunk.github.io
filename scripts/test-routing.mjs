#!/usr/bin/env node
// Regression test for hash-based post routing in index.html.
//
// The renderer loads index.md on startup, but it also understands
// `index.html#some-post`: on page load it should fetch `some-post.md`
// and leave the hash in the address bar. This test runs the bundled
// renderer from index.html against a tiny fake DOM and checks that a
// reload of a shared post URL (and a plain home-page load) do the
// right thing. No dependencies required: `node scripts/test-routing.mjs`.

import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const html = readFileSync(resolve(root, "index.html"), "utf8");
const bundle = html.match(/<script type="module">([\s\S]*?)<\/script>/)?.[1];
const rendererTag = html.match(/<mark-down\b[^>]*>/)?.[0] ?? "";
const indexDoc =
  rendererTag.match(/\bindex\s*=\s*"([^"]+)"/)?.[1] ?? "index.md";

assert(bundle, "index.html should contain the inlined renderer bundle");
assert(
  !/\bsrc\s*=/.test(rendererTag),
  "<mark-down> must not hardcode src, otherwise its hash routing is skipped",
);

function fakeNode(tagName = "div") {
  const attrs = new Map();
  const children = [];
  return {
    tagName: tagName.toUpperCase(),
    firstChild: null,
    styleSheet: undefined,
    children,
    innerHTML: "",
    textContent: "",
    setAttribute(name, value) { attrs.set(name, String(value)); },
    getAttribute(name) { return attrs.get(name) ?? null; },
    hasAttribute(name) { return attrs.has(name); },
    removeAttribute(name) { attrs.delete(name); },
    appendChild(child) {
      children.push(child);
      this.firstChild = children[0];
      return child;
    },
    removeChild(child) {
      children.splice(children.indexOf(child), 1);
      this.firstChild = children[0] ?? null;
      return child;
    },
    addEventListener() {},
    querySelector() { return null; },
    querySelectorAll() { return []; },
  };
}

// Just enough of an HTMLElement for the bundled custom element to
// upgrade and expose connectedCallback().
class FakeHTMLElement {
  constructor() {
    this.attrs = new Map();
    this.children = [];
    this.innerHTML = "";
  }
  setAttribute(name, value) { this.attrs.set(name, String(value)); }
  getAttribute(name) { return this.attrs.get(name) ?? null; }
  hasAttribute(name) { return this.attrs.has(name); }
  removeAttribute(name) { this.attrs.delete(name); }
  addEventListener() {}
  querySelector() { return null; }
  querySelectorAll() { return []; }
}

const head = fakeNode("head");
globalThis.document = {
  baseURI: "http://localhost/index.html",
  head,
  createElement: (tag) => fakeNode(tag),
  createTextNode: (text) => ({ text }),
  querySelector: (selector) => (selector === "head" ? head : null),
  addEventListener() {},
};

globalThis.window = {
  location: {
    hash: "",
    pathname: "/index.html",
    search: "",
    href: "http://localhost/index.html",
  },
  addEventListener() {},
};
globalThis.HTMLElement = FakeHTMLElement;

let Renderer;
globalThis.customElements = {
  define(name, cls) { if (name === "mark-down") Renderer = cls; },
  get() { return undefined; },
};

const fetches = [];
globalThis.fetch = async (url) => {
  fetches.push(String(url));
  return {
    ok: true,
    async text() {
      return "---\ntitle: Test Post\ndate: 2026-01-01\n---\n# Test\n\nBody.\n";
    },
  };
};

const historyCalls = [];
globalThis.history = {
  replaceState(state, _title, url) { historyCalls.push({ state, url }); },
  pushState(state, _title, url) { historyCalls.push({ state, url }); },
};

new Function(bundle)(); // eslint-disable-line no-new-func
assert(Renderer, "the bundle should register the <mark-down> element");

const flush = async () => {
  // loadSrc() is async (fetch + view transition); two ticks are enough
  // for the fake fetch promises above to settle.
  await new Promise((resolveTick) => setImmediate(resolveTick));
  await new Promise((resolveTick) => setImmediate(resolveTick));
};

function load(hash) {
  fetches.length = 0;
  historyCalls.length = 0;
  window.location.hash = hash;
  const note = new Renderer();
  note.setAttribute("index", indexDoc);
  note.connectedCallback();
  return note;
}

// A shared/reloaded post URL: fetch the post, keep the hash.
load("#how-to-write-a-post");
await flush();
assert(
  fetches.some((url) => url.endsWith("/how-to-write-a-post.md")),
  `#how-to-write-a-post should load its Markdown, got: ${fetches.join(", ")}`,
);
assert(
  !fetches.some((url) => url.endsWith(`/${indexDoc}`)),
  "a post hash must not fall back to the index document",
);
assert(
  historyCalls.some((call) => String(call.url).includes("#how-to-write-a-post")),
  "the post hash should stay in the address bar",
);
assert.equal(historyCalls[0]?.state?.target, "how-to-write-a-post.md");

// A plain home-page load: no hash, so use the index document.
load("");
await flush();
assert.deepEqual(fetches, [`http://localhost/${indexDoc}`]);

console.log("Routing checks passed: deep links and reloads open the right post.");
