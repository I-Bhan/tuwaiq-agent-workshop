import assert from "node:assert/strict";
import { afterEach, test } from "node:test";
import { loadSavedReports, saveDiagnosticReport } from "../src/reportStorage.js";

const originalStorage = globalThis.localStorage;

function makeStorage(initial = "[]") {
  const values = new Map([["maker-diagnostic-reports", initial]]);
  return {
    getItem(key) { return values.get(key) ?? null; },
    setItem(key, value) { values.set(key, value); },
  };
}

afterEach(() => {
  if (originalStorage === undefined) delete globalThis.localStorage;
  else globalThis.localStorage = originalStorage;
});

test("a saved diagnostic report can be loaded again from browser storage", () => {
  globalThis.localStorage = makeStorage();
  const report = { id: "report-1", savedAt: "2026-12-05T10:00:00Z", diagnosis: { issue: "stringing" }, visual: null };
  assert.deepEqual(saveDiagnosticReport(report, loadSavedReports()), [report]);
  assert.deepEqual(loadSavedReports(), [report]);
});

test("invalid stored JSON and non-report entries are ignored", () => {
  globalThis.localStorage = makeStorage("not-json");
  assert.deepEqual(loadSavedReports(), []);
  globalThis.localStorage = makeStorage(JSON.stringify([{ id: 5 }, { id: "ok", savedAt: "today" }]));
  assert.deepEqual(loadSavedReports(), [{ id: "ok", savedAt: "today" }]);
});

test("storage failures are reported without discarding the current report list", () => {
  globalThis.localStorage = { getItem() { return "[]"; }, setItem() { throw new Error("quota"); } };
  const prior = [{ id: "old", savedAt: "today" }];
  assert.equal(saveDiagnosticReport({ id: "new", savedAt: "today" }, prior), null);
});

test("only the newest twenty reports are kept", () => {
  globalThis.localStorage = makeStorage();
  const existing = Array.from({ length: 20 }, (_, index) => ({ id: `old-${index}`, savedAt: "today" }));
  const next = saveDiagnosticReport({ id: "new", savedAt: "today" }, existing);
  assert.equal(next.length, 20);
  assert.equal(next[0].id, "new");
  assert.equal(next.some(report => report.id === "old-19"), false);
});
