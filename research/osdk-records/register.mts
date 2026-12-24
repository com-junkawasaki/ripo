#!/usr/bin/env node
/**
 * Registers the research records through the create actions of `osdk/` and reads every one back (KOTOBA-1038, KOTOBA-1039).
 *
 *   node research/osdk-records/register.mts --write   # register, read back, write records.json
 *   node research/osdk-records/register.mts --check   # same, and fail when the committed file differs
 *
 * Each record goes VALIDATE_ONLY first and VALIDATE_AND_EXECUTE with the same digest after. Parameters are checked
 * against the compiled ontology (`osdk/ontology-metadata.json`), because the runtime itself only checks the primary key.
 * Needs the SDK build of `osdk/` (`pnpm run build-sdk`).
 */
import { createHash } from "node:crypto";
import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

import { ACTION_BINDINGS, ONTOLOGY_RID } from "../../osdk/constants.mts";
import { computeValidationDigest, createDomainOsdkRuntime } from "../../osdk/runtime.mts";
import { ROOT, buildPlan, type Plan, type PlannedRecord } from "./build-records.mts";

export const RECORDS_FILE = "research/osdk-records/records.json";
interface Parameter { dataType: { type: string }; required: boolean; validation?: { defaultValidation?: { allowedValues?: { options?: { value: string }[] } } } }
const metadata = JSON.parse(readFileSync(join(ROOT, "osdk/ontology-metadata.json"), "utf8")) as { actionTypes: Record<string, { parameters: Record<string, Parameter> }> };

/** Every difference between the parameters and the action type of the compiled ontology. */
export function parameterErrors(action: string, params: Readonly<Record<string, unknown>>): string[] {
  const declared = metadata.actionTypes[action]?.parameters;
  if (!declared) return [`unknown action ${action}`];
  const errors = Object.entries(declared).flatMap(([name, p]) => (p.required && params[name] === undefined ? [`${name} is missing`] : []));
  for (const [name, value] of Object.entries(params)) {
    const p = declared[name];
    if (!p) { errors.push(`${name} is not a parameter of ${action}`); continue; }
    const type = p.dataType.type;
    const ok = type === "string" ? typeof value === "string" : type === "boolean" ? typeof value === "boolean"
      : type === "double" ? typeof value === "number" && Number.isFinite(value) : type === "integer" ? Number.isSafeInteger(value)
      : type === "timestamp" ? typeof value === "string" && !Number.isNaN(Date.parse(value)) : false;
    if (!ok) errors.push(`${name} is not a ${type}`);
    const options = p.validation?.defaultValidation?.allowedValues?.options;
    if (options && !options.some((o) => o.value === value)) errors.push(`${name} has a value outside the allowed ones`);
  }
  return errors;
}

export function registerRecords(planned: readonly PlannedRecord[]) {
  const runtime = createDomainOsdkRuntime();
  for (const { action, params } of planned) {
    const digest = computeValidationDigest(params);
    for (const mode of ["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"] as const) {
      const payload = { ...params, executionMode: mode, validationDigest: digest };
      const errors = parameterErrors(action, payload);
      if (errors.length > 0) throw new Error(`${String(params.entityId)}: ${errors.join("; ")}`);
      const result = runtime.executeAction(action, mode, payload);
      if (!result.ok) throw new Error(`${String(params.entityId)}: ${result.reason}`);
    }
  }
  // Read back by id and compare every field that was sent.
  return planned.map(({ action, params }) => {
    const objectType = ACTION_BINDINGS[action].objectType;
    const found = runtime.listObjects(objectType).filter((o) => o.__primaryKey === params.entityId);
    if (found.length !== 1 || Object.entries(params).some(([k, v]) => found[0]![k] !== v)) throw new Error(`read-back of ${String(params.entityId)} differs`);
    return { objectType, action, validationDigest: String(found[0]!.validationDigest), ...params };
  });
}

export function render(plan: Plan): string {
  const objects = registerRecords(plan.records);
  const counts: Record<string, number> = {};
  for (const o of objects) counts[o.objectType] = (counts[o.objectType] ?? 0) + 1;
  const body = {
    schema: "ripo-osdk-records.v1", ontologyRid: ONTOLOGY_RID,
    ontologySha256: createHash("sha256").update(readFileSync(join(ROOT, "osdk/ontology.json"))).digest("hex"),
    inputs: plan.inputs, counts, total: objects.length, notRegistered: plan.notRegistered, authority: "assessment-only", objects,
  };
  return `${JSON.stringify(body, null, 1)}\n`;
}

if (process.argv[1] === import.meta.filename) {
  const text = render(buildPlan());
  const file = join(ROOT, RECORDS_FILE);
  if (process.argv.includes("--write")) writeFileSync(file, text);
  else if (!process.argv.includes("--check")) throw new Error("use --write or --check");
  else if (readFileSync(file, "utf8") !== text) { console.error(`${RECORDS_FILE} is out of date`); process.exit(1); }
  const { counts, total, notRegistered } = JSON.parse(text);
  console.log(JSON.stringify({ ok: true, counts, total, notRegistered, sha256: createHash("sha256").update(text).digest("hex") }));
}
