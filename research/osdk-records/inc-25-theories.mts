/**
 * Inc and 25 mathematical theories: the research record of 2026-12-12 (KOTOBA-1039) as typed source data.
 *
 * Everything here is a hypothesis. The score vectors are the subjective ones of the research document, kept unchanged;
 * nine theories were added to the list without a vector and stay unscored. No benchmark B01-B20 has ever been run.
 */
export const SOURCE = "https://linear.app/kotobalabs/document/a1880674e383" as const;
export const RECORDED_AT = "2026-12-12T05:59:26.581Z" as const;

/** Evaluation axes and their weights, in the order of every score vector. The weights sum to 59. */
export const AXES = [
  ["cpu", 4], ["gpu", 3], ["ram-cache", 4], ["storage", 4], ["network", 5], ["knowledge", 4], ["llm", 4], ["proof", 3],
  ["security", 5], ["termination-resource", 5], ["dag-cid", 5], ["parallel-distributed", 5], ["determinism", 5], ["development", 3],
] as const;

export interface Theory { readonly id: string; readonly name: string; readonly group: "original-16" | "added-9" | "inc"; readonly scores: readonly number[] | null }
const t = (id: string, name: string, group: Theory["group"], scores: readonly number[] | null = null): Theory => ({ id, name, group, scores });

export const THEORIES: readonly Theory[] = [
  t("rewriting-logic", "Rewriting logic", "original-16", [8, 7, 8, 9, 9, 9, 9, 9, 9, 8, 10, 9, 9, 8]),
  t("term-rewriting", "Term rewriting", "original-16", [9, 8, 8, 9, 8, 8, 9, 8, 8, 9, 10, 9, 9, 8]),
  t("dependent-lambda", "Dependent typed lambda calculus", "original-16", [8, 6, 7, 8, 7, 9, 8, 10, 10, 10, 8, 7, 9, 8]),
  t("matching-logic", "Matching Logic", "original-16", [7, 6, 7, 8, 9, 9, 8, 10, 9, 8, 9, 9, 8, 7]),
  t("graph-rewriting", "Graph rewriting", "original-16", [8, 8, 7, 9, 9, 10, 8, 7, 8, 7, 10, 10, 8, 7]),
  t("linear-logic", "Linear logic", "original-16", [8, 8, 9, 8, 8, 8, 7, 9, 10, 8, 8, 9, 8, 6]),
  t("acl2", "ACL2 computational logic", "original-16", [8, 5, 8, 8, 7, 8, 9, 10, 9, 10, 9, 6, 10, 8]),
  t("equational-logic", "Equational logic / many-sorted algebra", "original-16", [8, 7, 8, 8, 8, 9, 8, 9, 8, 9, 9, 7, 9, 8]),
  t("hol", "Higher-order logic", "original-16", [7, 5, 7, 8, 7, 9, 7, 10, 9, 9, 8, 6, 9, 8]),
  t("interaction-nets", "Interaction nets", "original-16", [8, 10, 6, 8, 8, 5, 7, 6, 7, 6, 10, 10, 8, 6]),
  t("combinatory-logic", "Combinatory logic", "original-16", [8, 8, 7, 8, 7, 6, 7, 7, 6, 6, 10, 8, 8, 7]),
  t("horn-clauses", "Horn clauses", "original-16", [7, 6, 8, 9, 8, 10, 9, 7, 7, 7, 8, 8, 8, 9]),
  t("category-theory", "Category theory", "original-16", [6, 6, 7, 8, 8, 10, 7, 9, 8, 7, 9, 8, 8, 5]),
  t("constructive-sets", "Constructive set theory", "original-16", [5, 4, 6, 7, 6, 10, 7, 10, 8, 7, 7, 5, 8, 5]),
  t("topos-theory", "Topos theory", "original-16", [5, 4, 6, 7, 7, 10, 6, 10, 8, 6, 8, 6, 8, 4]),
  t("realizability", "Realizability", "original-16", [6, 5, 6, 7, 6, 8, 7, 9, 8, 8, 7, 6, 8, 5]),
  t("universal-coalgebra", "Universal coalgebra", "added-9"),
  t("relational-monoids", "Relational monoids", "added-9"),
  t("bigraphs", "Bigraphical reactive systems", "added-9"),
  t("universal-algebra", "Universal algebra", "added-9"),
  t("process-algebra", "Process algebra", "added-9"),
  t("relation-algebra", "Relation algebra", "added-9"),
  t("hypergraphs", "Hypergraphs", "added-9"),
  t("non-well-founded-sets", "Non-well-founded sets", "added-9"),
  t("relational-type-theory", "Relational type theory", "added-9"),
  t("inc", "Inc", "inc", [7, 7, 8, 9, 9, 10, 9, 9, 8, 6, 9, 9, 7, 5]),
];

/** Proposed Inc correspondences. None is proven, so each is an observation of a claim, not evidence of a correspondence. */
export const INC_CORRESPONDENCES: readonly { readonly id: string; readonly inc: string; readonly theory: string; readonly claim: string; readonly open: string }[] = [
  { id: "boundary-coalgebra", inc: "Boundary / observations", theory: "universal-coalgebra", claim: "coalgebra X -> F(X), bisimulation and quotient", open: "definitions not checked against a pinned revision" },
  { id: "resonance-relational-monoid", inc: "Resonance R in I^3", theory: "relational-monoids", claim: "relational operation", open: "a monoid only if unit and associativity are established" },
  { id: "exact-quotient-congruence", inc: "exact quotient descent", theory: "universal-algebra", claim: "congruence", open: "not formalized" },
  { id: "translation-morphism", inc: "translation", theory: "category-theory", claim: "structure-preserving morphism", open: "not formalized" },
  { id: "place-link-bigraph", inc: "place / link structure", theory: "bigraphs", claim: "bigraph place and link graphs", open: "not formalized" },
  { id: "dynamics-process-algebra", inc: "dynamic behaviour", theory: "process-algebra", claim: "process algebra", open: "not formalized" },
  { id: "execution-rewriting-logic", inc: "SelectedMode / execution", theory: "rewriting-logic", claim: "execution selection in rewriting logic", open: "bialgebraic compatibility is unproven" },
];

export const BENCHMARKS: readonly (readonly [string, string])[] = [
  ["B01", "integer and bit operations"], ["B02", "floating point"], ["B03", "recursion"], ["B04", "sort and aggregate"], ["B05", "matrix"],
  ["B06", "parallel graph reduction"], ["B07", "AST traversal"], ["B08", "DAG deduplication"], ["B09", "CID computation"], ["B10", "persistence"],
  ["B11", "delta sync"], ["B12", "ontology queries"], ["B13", "recursive inference"], ["B14", "LLM tasks"], ["B15", "proof and check"],
  ["B16", "negative security cases"], ["B17", "termination and resource certificates"], ["B18", "asset conservation"], ["B19", "scaling"], ["B20", "cross-architecture reproducibility"],
];

/** Weighted total on a 0-10 scale, or null when the theory has no vector. Subjective, not a performance ranking. */
export function hypothesisTotal(theory: Theory): number | null {
  if (theory.scores === null) return null;
  const weight = AXES.reduce((s, [, w]) => s + w, 0);
  return Math.round((theory.scores.reduce((s, v, i) => s + v * AXES[i]![1], 0) / weight) * 1000) / 1000;
}
