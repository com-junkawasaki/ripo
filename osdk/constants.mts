export const REPO_FULL_NAME = "com-junkawasaki/ripo" as const;
export const ONTOLOGY_RID = "ri.ontology.main.ontology.com-junkawasaki-ripo-v1" as const;
export const ONTOLOGY_NAMESPACE = "com.junkawasaki.riporelationalontology" as const;
export const ONTOLOGY_API_NAME = "comJunkawasakiRipo" as const;
export const ONTOLOGY_DISPLAY_NAME = "RIPO Relational Informational Process Ontology" as const;
export const ONTOLOGY_SUMMARY = "An ontology for modeling relational informational processes, individuation, evidence-backed correspondence, and lineage tracking within the RIPO research framework." as const;
export const INTERFACE_API_NAME = "gov.DomainGovernedArtifact" as const;
export const CROSS_ONTOLOGY_MODE = true as const;
export const ONTOLOGY_VERIFICATION_STATE = "hypothesis" as const;
export const CANONICAL_PARENT_OBJECT = "oac.SekaiShushuDomain" as const;
export const CANONICAL_PARENT_INTERFACE = "gov.DomainGovernedArtifact" as const;
export const IMPORTED_ONTOLOGY_REFS = ["west-manifest.governance-core (gov.DomainGovernedArtifact, gov.RepositoryAnchor)","itonami.oac.keisan.shushu (oac.SekaiShushuDomain)"] as const;
export const CROSS_ONTOLOGY_LINKS = [
  {
    "apiName": "ripoRelationalOntologyToRepositoryAnchor",
    "fromObject": "RelationalProcess",
    "targetObject": "gov.RepositoryAnchor",
    "targetOntology": "west-manifest.governance-core",
    "foreignKey": "repositoryAnchorId"
  },
  {
    "apiName": "ripoRelationalOntologyToCanonicalParent",
    "fromObject": "RelationalProcess",
    "targetObject": "oac.SekaiShushuDomain",
    "targetOntology": "itonami.oac.keisan.shushu",
    "foreignKey": "canonicalTargetId"
  }
] as const;
export const MD_DOCS_INDEXED = 9 as const;
export const SDK_PACKAGE_NAME = "@itonami/ripo-relational-ontology-osdk/1" as const;
export const GREEN_CROSS_ADR = "ADR-2608130100" as const;
export const CREDENTIAL_CARDS_ADR = "ADR-0093" as const;
export const RESERVED_YATAVERSE_PORT = 8788 as const;

export const EXECUTION_MODES = ["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"] as const;
export type ExecutionMode = (typeof EXECUTION_MODES)[number];

export const GOVERNANCE_STATUSES = ["admitted", "passed", "recorded", "blocked"] as const;
export type GovernanceStatus = (typeof GOVERNANCE_STATUSES)[number];

export const OBJECT_TYPE_PRIMARY_KEYS = {
  "RelationalProcess": "entityId",
  "ObservationRecord": "entityId",
  "CandidateIndividual": "entityId",
  "EvidenceCorrespondence": "entityId",
  "LineageContour": "entityId",
  "ValidationArtifact": "entityId"
} as const;
export const ACTION_BINDINGS = {
  "extract-candidate": {
    "objectType": "CandidateIndividual",
    "primaryKey": "entityId"
  },
  "establish-correspondence": {
    "objectType": "EvidenceCorrespondence",
    "primaryKey": "entityId"
  },
  "render-lineage-contour": {
    "objectType": "LineageContour",
    "primaryKey": "entityId"
  },
  "run-validation": {
    "objectType": "ValidationArtifact",
    "primaryKey": "entityId"
  },
  "archive-observation": {
    "objectType": "ObservationRecord",
    "primaryKey": "entityId"
  }
} as const;
export type ActionApiName = keyof typeof ACTION_BINDINGS;
