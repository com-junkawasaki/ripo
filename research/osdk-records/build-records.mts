/**
 * Turns the RIPO results and the Inc / 25 theories into parameters of the create actions of `osdk/`.
 *
 * Nothing is projected silently: an unknown record type, relation kind or membership value stops the build, and every
 * source record that is deliberately not registered is counted with its reason. A benchmark that was never run becomes
 * an ObservationRecord that says `unmeasured`; it can not become a ValidationArtifact, which needs a pass rate.
 */
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";
import { join, resolve } from "node:path";

import type { ActionApiName } from "../../osdk/constants.mts";
import { AXES, BENCHMARKS, INC_CORRESPONDENCES, RECORDED_AT, SOURCE, THEORIES, hypothesisTotal } from "./inc-25-theories.mts";

export const ROOT = resolve(import.meta.dirname, "../..");
/** Commit time of results/hypotheses.jsonld, the export these records come from. */
const RIPO_RECORDED_AT = "2026-10-31T04:19:49.000Z";
const RUN_ID = "urn:ripo:run:654-v02";
const TAU = "1.0";

export interface PlannedRecord { readonly action: ActionApiName; readonly params: Readonly<Record<string, string | number | boolean>> }
export interface Plan { readonly records: readonly PlannedRecord[]; readonly notRegistered: readonly { type: string; count: number; reason: string }[]; readonly inputs: Readonly<Record<string, string>> }

interface Hypothesis { "@id"?: string; "@type": string | string[]; [key: string]: unknown }
interface Link { source: number; target: number; overlap: string[]; handoffs: [string, string][]; kind: string }
interface Frame { t: number; ids: string[]; adjacency: number[][]; handoffs: unknown[]; results: Record<string, { labels: number[]; score: number; ties: number; status: string }> }
interface Scenario { key: string; title: string; note: string; frames: Frame[]; lineages: Record<string, { links: Link[] }[]> }

const sha256 = (s: string | Uint8Array) => createHash("sha256").update(s).digest("hex");
const KINDS = new Set(["member_continuity", "split", "merge", "handoff"]);

export function readInputs(root = ROOT): { graph: Hypothesis[]; scenarios: Scenario[]; interventions: { name: string; final: number }[]; texts: Record<string, string> } {
  const files = ["results/hypotheses.jsonld", "results/experiment.json", "results/tests.txt", "results/rdf-validation.json", "results/viewer-test.json", "results/awai-live/summary.json"];
  const texts = Object.fromEntries(files.map((f) => [f, readFileSync(join(root, f), "utf8")]));
  const experiment = JSON.parse(texts["results/experiment.json"]!);
  return {
    graph: JSON.parse(texts["results/hypotheses.jsonld"]!)["@graph"],
    scenarios: experiment.scenarios,
    interventions: experiment.interventions.results.map((r: { name: string; final_mean: number }) => ({ name: r.name, final: r.final_mean })),
    texts,
  };
}

export function buildRipoRecords(input: ReturnType<typeof readInputs>): Pick<Plan, "records" | "notRegistered"> {
  const base = { egressPermitted: false, governanceStatus: "recorded", createdAt: RIPO_RECORDED_AT, repositoryAnchorId: "com-junkawasaki/ripo" };
  const records: PlannedRecord[] = [];
  const skipped = new Map<string, number>();
  const candidates = new Map<string, string[]>();
  const observe = (entityId: string, observationSource: string, raw: object, extra: object = {}) =>
    records.push({ action: "archive-observation", params: { ...base, entityId, observationSource, observationTimestamp: RIPO_RECORDED_AT, rawData: JSON.stringify(raw), isVerified: true, ...extra } });

  for (const h of input.graph) {
    const type = ([] as string[]).concat(h["@type"])[0]!;
    const id = h["@id"] ?? "";
    if (type === "ripo:ExtractionRun") {
      if (id !== RUN_ID) throw new Error(`unknown run ${id}`);
      observe(id, "results/hypotheses.jsonld", { kind: "extraction-run", dataClass: "synthetic", inputSha256: h["ripo:inputSHA256"], algorithmVersion: h["ripo:algorithmVersion"], markovTime: h["ripo:markovTime"] });
    } else if (type === "ripo:IndividuationHypothesis") {
      const [, , key, step, block] = id.split(":");
      const frame = input.scenarios.find((s) => s.key === key)?.frames[Number(step!.slice(1))];
      const result = frame?.results[TAU];
      const members = (h.members as string[]).map((m) => m.split(":").at(-1)!);
      if (!frame || !result || h.generatedBy !== RUN_ID) throw new Error(`no source frame for ${id}`);
      const label = Number(block!.slice(1));
      const fromFrame = frame.ids.filter((_, i) => result.labels[i] === label);
      if (JSON.stringify(fromFrame) !== JSON.stringify(members)) throw new Error(`members of ${id} differ from results/experiment.json`);
      candidates.set(id, members);
      records.push({ action: "extract-candidate", params: { ...base, entityId: id, candidateLabel: `${key} step ${frame.t} block ${label}: ${members.join(" ")}`, extractionMethod: `markov-stability tau=1 exact enumeration; synthetic; ${RUN_ID}`, correspondenceStrength: result.score, ontologyVerificationState: "hypothesis" } });
    } else if (type === "ripo:MembershipAssessment") {
      const members = candidates.get(String(h.hypothesis));
      // A membership of 1 is already stated by the member list of the candidate. Any other value would be lost.
      if (h["ripo:membershipValue"] !== 1 || !members?.includes(String(h.members).split(":").at(-1)!)) throw new Error(`membership of ${String(h.hypothesis)} can not be registered without loss`);
      skipped.set(type, (skipped.get(type) ?? 0) + 1);
    } else if (type === "ripo:BoundaryRepresentation") {
      skipped.set(type, (skipped.get(type) ?? 0) + 1);
    } else if (type === "ripo:LineageAssertion") {
      const kind = String(h["ripo:correspondenceKind"]);
      const from = candidates.get(String(h.from)), to = candidates.get(String(h.to));
      if (!KINDS.has(kind) || !from || !to) throw new Error(`unsupported lineage ${id} (${kind})`);
      const evidence = JSON.parse(String(h["ripo:evidenceJSON"])) as Link;
      const union = new Set([...from, ...to]).size;
      records.push({ action: "establish-correspondence", params: { ...base, entityId: id, correspondenceType: kind, evidenceQuality: evidence.overlap.length / union, isReplicable: true,
        provenanceChain: JSON.stringify({ from: h.from, to: h.to, evidenceQualityIs: "shared members / all members", handoffs: evidence.handoffs, handoffsAre: "given as input, not authenticated", numericalIdentityClaimed: false, run: RUN_ID }), ontologyVerificationState: "hypothesis" } });
    } else throw new Error(`unsupported record type ${type}`);
  }

  for (const s of input.scenarios) {
    observe(`urn:ripo:scenario:${s.key}`, "results/experiment.json", { kind: "synthetic-scenario", title: s.title, note: s.note, frames: s.frames.length, blocksPerStepAtTau1: s.frames.map((f) => new Set(f.results[TAU]!.labels).size), adjacencySha256: sha256(JSON.stringify(s.frames.map((f) => f.adjacency))) });
    const depth = (() => {
      // Longest chain of recorded links; 0 when no step is linked to the next one.
      let best = 0, open = new Map<number, number>();
      for (const step of s.lineages[TAU] ?? []) {
        const next = new Map<number, number>();
        for (const l of step.links) next.set(l.target, Math.max(next.get(l.target) ?? 0, (open.get(l.source) ?? 0) + 1));
        open = next;
        best = Math.max(best, ...open.values());
      }
      return best;
    })();
    records.push({ action: "render-lineage-contour", params: { ...base, entityId: `urn:ripo:contour:${s.key}`, contourDimension: 2, temporalResolution: 1, inheritanceDepth: depth, isCanonical: false, ontologyVerificationState: "hypothesis" } });
  }
  observe("urn:ripo:interventions:toy-scm", "results/experiment.json", { kind: "known-toy-scm", dataClass: "synthetic", finalMean: Object.fromEntries(input.interventions.map((i) => [i.name, i.final])), notEvidenceOf: "causal autonomy" });
  const live = JSON.parse(input.texts["results/awai-live/summary.json"]!);
  observe("urn:ripo:awai-live:20261031", "results/awai-live/summary.json", { kind: "live-pilot", dataClass: "measured", status: live.status, plannedTrials: live.planned_trials, completedTrials: live.completed_trials, qualifiedImprovementPct: live.qualified_awai_improvement_pct }, { isVerified: false });

  const validate = (entityId: string, validationType: string, totalChecks: number, passRate: number) =>
    records.push({ action: "run-validation", params: { ...base, entityId, validationType, totalChecks, passRate, hasFailures: passRate < 1 } });
  const ran = /Ran (\d+) tests in [\d.]+s\s+OK\s*$/.exec(input.texts["results/tests.txt"]!);
  if (!ran) throw new Error("results/tests.txt does not record a passing run");
  validate("urn:ripo:validation:unittest", "python unittest, recorded in results/tests.txt", Number(ran[1]), 1);
  const rdf = JSON.parse(input.texts["results/rdf-validation.json"]!);
  if (rdf.hypothesis_records !== input.graph.length) throw new Error("results/rdf-validation.json covers another export");
  validate("urn:ripo:validation:rdf-shacl", "bounded RDF / SHACL conformance", 1, rdf.shacl_conforms === true ? 1 : 0);
  validate("urn:ripo:validation:viewer-dom-shim", "viewer DOM shim states; no browser layout check", JSON.parse(input.texts["results/viewer-test.json"]!).ui_states_checked, 1);

  const reasons: Record<string, string> = {
    "ripo:MembershipAssessment": "every value is 1 and is already stated by the candidate's member list",
    "ripo:BoundaryRepresentation": "display geometry only; one LineageContour per scenario is registered instead",
  };
  return { records, notRegistered: [...skipped].map(([type, count]) => ({ type, count, reason: reasons[type]! })) };
}

export function buildIncRecords(): PlannedRecord[] {
  const observe = (entityId: string, raw: object): PlannedRecord => ({ action: "archive-observation", params: {
    egressPermitted: false, governanceStatus: "recorded", createdAt: RECORDED_AT, repositoryAnchorId: "com-junkawasaki/ripo", ontologyVerificationState: "hypothesis",
    entityId, observationSource: SOURCE, observationTimestamp: RECORDED_AT, rawData: JSON.stringify(raw), isVerified: false,
  } });
  return [
    ...THEORIES.map((t) => observe(`urn:inc25:theory:${t.id}`, { kind: "mathematical-theory", name: t.name, group: t.group, claimStatus: "hypothesis",
      subjectiveScores: t.scores === null ? "unmeasured" : Object.fromEntries(AXES.map(([axis], i) => [axis, t.scores![i]])), subjectiveTotal: hypothesisTotal(t) ?? "unmeasured", measuredPerformance: "unmeasured" })),
    ...INC_CORRESPONDENCES.map((c) => observe(`urn:inc25:correspondence:${c.id}`, { kind: "proposed-correspondence", inc: c.inc, theory: `urn:inc25:theory:${c.theory}`, claim: c.claim, claimStatus: "hypothesis", open: c.open })),
    ...BENCHMARKS.map(([id, name]) => observe(`urn:inc25:benchmark:${id}`, { kind: "benchmark", name, status: "unmeasured", result: null })),
  ];
}

export function buildPlan(root = ROOT): Plan {
  const input = readInputs(root);
  const ripo = buildRipoRecords(input);
  return { records: [...ripo.records, ...buildIncRecords()], notRegistered: ripo.notRegistered, inputs: Object.fromEntries(Object.entries(input.texts).map(([f, t]) => [f, sha256(t)])) };
}
