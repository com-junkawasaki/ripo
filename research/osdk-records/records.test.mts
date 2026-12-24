import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { join } from "node:path";
import { test } from "node:test";

import { ROOT, buildIncRecords, buildPlan, buildRipoRecords, readInputs } from "./build-records.mts";
import { AXES, BENCHMARKS, THEORIES, hypothesisTotal } from "./inc-25-theories.mts";
import { RECORDS_FILE, parameterErrors, registerRecords, render } from "./register.mts";

test("the committed records are what the actions return today", () => {
  assert.equal(readFileSync(join(ROOT, RECORDS_FILE), "utf8"), render(buildPlan()));
});

test("every record of the RIPO export is registered or counted with a reason", () => {
  const input = readInputs();
  const { records, notRegistered } = buildRipoRecords(input);
  const fromExport = records.filter((r) => input.graph.some((h) => h["@id"] === r.params.entityId)).length;
  assert.equal(fromExport + notRegistered.reduce((s, n) => s + n.count, 0), input.graph.length);
  assert.ok(notRegistered.every((n) => n.reason.length > 0));
});

test("an unsupported type, relation kind or partial membership stops the build", () => {
  for (const change of [
    (g: any[]) => { g[5]["@type"] = "ripo:SignedRelation"; },
    (g: any[]) => { g.find((h) => h["@type"] === "ripo:LineageAssertion")["ripo:correspondenceKind"] = "sameAs"; },
    (g: any[]) => { g.find((h) => h["@type"] === "ripo:MembershipAssessment")["ripo:membershipValue"] = 0.5; },
    (g: any[]) => { g.find((h) => h["@type"] === "ripo:IndividuationHypothesis").members.pop(); },
  ]) {
    const input = structuredClone(readInputs());
    change(input.graph);
    assert.throws(() => buildRipoRecords(input), /unsupported|without loss|differ/);
  }
});

test("a benchmark that never ran stays unmeasured and can not become a validation", () => {
  const inc = buildIncRecords();
  const benchmarks = inc.filter((r) => String(r.params.entityId).startsWith("urn:inc25:benchmark:"));
  assert.equal(benchmarks.length, 20);
  for (const b of benchmarks) assert.deepEqual([JSON.parse(String(b.params.rawData)).status, b.params.isVerified, b.action], ["unmeasured", false, "archive-observation"]);
  const errors = parameterErrors("run-validation", { ...benchmarks[0]!.params, executionMode: "VALIDATE_ONLY", validationDigest: "x" });
  assert.ok(errors.includes("passRate is missing"));
});

test("25 theories plus Inc keep the original vectors; unscored ones have no total", () => {
  assert.equal(THEORIES.filter((t) => t.group !== "inc").length, 25);
  assert.equal(THEORIES.filter((t) => t.scores !== null).length, 17);
  assert.equal(AXES.reduce((s, [, w]) => s + w, 0), 59);
  assert.ok(THEORIES.every((t) => t.scores === null || t.scores.length === AXES.length));
  assert.equal(hypothesisTotal(THEORIES.find((t) => t.id === "bigraphs")!), null);
  assert.equal(BENCHMARKS.length, 20);
});

test("registering the same record twice is refused", () => {
  const [first] = buildIncRecords();
  assert.throws(() => registerRecords([first!, first!]), /Duplicate/);
});
