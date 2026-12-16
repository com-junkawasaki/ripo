import {
  type InterfaceType,
  type ObjectType,
  OntologyEntityTypeEnum,
  defineCreateObjectAction,
  defineLink,
  defineObject,
  importOntologyEntity,
  importSharedPropertyType,
} from "@osdk/maker";

const str = () => ({ type: "string" as const });
const int = () => ({ type: "integer" as const });
const dbl = () => ({ type: "double" as const });
const bool = () => ({ type: "boolean" as const });
const ts = () => ({ type: "timestamp" as const });

const oneOf = (values: readonly string[]) => ({
  type: "oneOf" as const,
  oneOf: values.map((value) => ({
    label: value,
    value: { type: "string" as const, string: value },
  })),
});

const reqStr = () => ({ customParameterType: "string" as const, required: true });
const reqInt = () => ({ customParameterType: "integer" as const, required: true });
const reqDbl = () => ({ customParameterType: "double" as const, required: true });
const reqBool = () => ({ customParameterType: "boolean" as const, required: true });
const reqTs = () => ({ customParameterType: "timestamp" as const, required: true });
const reqChoice = (values: readonly string[]) => ({
  customParameterType: "string" as const,
  required: true,
  allowedValues: oneOf(values),
});

// Canonical SharedPropertyTypes imported from com-junkawasaki/west-manifest governance-core (zero local duplication)
export const sptValidationDigest = importSharedPropertyType({
  apiName: "validationDigest",
  packageName: "gov",
  typeHint: "string",
});
export const sptExecutionMode = importSharedPropertyType({
  apiName: "executionMode",
  packageName: "gov",
  typeHint: "string",
});
export const sptEgressPermitted = importSharedPropertyType({
  apiName: "egressPermitted",
  packageName: "gov",
  typeHint: "boolean",
});
export const sptGovernanceStatus = importSharedPropertyType({
  apiName: "governanceStatus",
  packageName: "gov",
  typeHint: "string",
});

// Canonical InterfaceType imported from west-manifest.governance-core
export const extDomainGovernedArtifact = {
  __type: OntologyEntityTypeEnum.INTERFACE_TYPE,
  apiName: "gov.DomainGovernedArtifact",
  displayMetadata: {
    displayName: "DomainGovernedArtifact",
    description: "Canonical governed artifact interface imported from west-manifest governance-core.",
  },
  status: { type: "active" as const },
  extendsInterfaces: [],
  links: [],
  propertiesV2: {
    "gov.validationDigest": { required: true, sharedPropertyType: sptValidationDigest },
    "gov.executionMode": { required: true, sharedPropertyType: sptExecutionMode },
    "gov.egressPermitted": { required: true, sharedPropertyType: sptEgressPermitted },
    "gov.governanceStatus": { required: true, sharedPropertyType: sptGovernanceStatus },
  },
  propertiesV3: {
    "gov.validationDigest": { required: true, sharedPropertyType: sptValidationDigest },
    "gov.executionMode": { required: true, sharedPropertyType: sptExecutionMode },
    "gov.egressPermitted": { required: true, sharedPropertyType: sptEgressPermitted },
    "gov.governanceStatus": { required: true, sharedPropertyType: sptGovernanceStatus },
  },
} as const;
importOntologyEntity(extDomainGovernedArtifact as unknown as Parameters<typeof importOntologyEntity>[0]);

// Canonical parent ObjectTypes imported for cross-ontology defineLink
export const extRepositoryAnchor = {
  __type: OntologyEntityTypeEnum.OBJECT_TYPE,
  apiName: "gov.RepositoryAnchor",
  displayName: "Repository Anchor",
  pluralDisplayName: "Repository Anchors",
  primaryKeyPropertyApiName: "repoId",
  titlePropertyApiName: "repoId",
  properties: [
    { apiName: "repoId", type: "string", displayName: "Repository ID" },
    { apiName: "org", type: "string", displayName: "Owned Organization" },
    { apiName: "verificationState", type: "string", displayName: "Verification State" },
  ],
} as const;
importOntologyEntity(extRepositoryAnchor as unknown as Parameters<typeof importOntologyEntity>[0]);

export const extCanonicalParent = {
  __type: OntologyEntityTypeEnum.OBJECT_TYPE,
  apiName: "oac.SekaiShushuDomain",
  displayName: "Sekai Shushu Domain",
  pluralDisplayName: "Sekai Shushu Domains",
  primaryKeyPropertyApiName: "domainId",
  titlePropertyApiName: "domainId",
  properties: [
    { apiName: "domainId", type: "string", displayName: "Canonical Parent ID" },
    { apiName: "canonicalCode", type: "string", displayName: "Canonical Code" },
  ],
} as const;
importOntologyEntity(extCanonicalParent as unknown as Parameters<typeof importOntologyEntity>[0]);

const interfaceMapping = [
  {
    implements: extDomainGovernedArtifact as unknown as InterfaceType,
    propertyMapping: [
      { interfaceProperty: "gov.validationDigest", mapsTo: "validationDigest" },
      { interfaceProperty: "gov.executionMode", mapsTo: "executionMode" },
      { interfaceProperty: "gov.egressPermitted", mapsTo: "egressPermitted" },
      { interfaceProperty: "gov.governanceStatus", mapsTo: "governanceStatus" },
    ],
  },
];

export const objRelationalProcess = defineObject({
  apiName: "RelationalProcess",
  displayName: "Relational Process",
  pluralDisplayName: "Relational Processes",
  description: "A finite Markov process that extracts model-relative candidates from observations and records evidence-backed correspondence.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    processVersion: str(),
    tiePolicy: str(),
    contourField: str(),
    isActive: bool(),
    lastExecution: ts(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const objObservationRecord = defineObject({
  apiName: "ObservationRecord",
  displayName: "Observation Record",
  pluralDisplayName: "Observation Records",
  description: "A recorded observation that serves as input to the relational process for candidate extraction.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    observationSource: str(),
    observationTimestamp: ts(),
    rawData: str(),
    confidenceScore: dbl(),
    isVerified: bool(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const objCandidateIndividual = defineObject({
  apiName: "CandidateIndividual",
  displayName: "Candidate Individual",
  pluralDisplayName: "Candidate Individuals",
  description: "A model-relative candidate extracted from observations; does not assert real individuality, aliveness, consciousness, or causal autonomy.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    candidateLabel: str(),
    extractionMethod: str(),
    correspondenceStrength: dbl(),
    individuationScore: dbl(),
    discoveredAt: ts(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const objEvidenceCorrespondence = defineObject({
  apiName: "EvidenceCorrespondence",
  displayName: "Evidence Correspondence",
  pluralDisplayName: "Evidence Correspondences",
  description: "A record linking observations to candidate individuals with evidence-backed correspondence claims.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    correspondenceType: str(),
    evidenceQuality: dbl(),
    isReplicable: bool(),
    establishedAt: ts(),
    provenanceChain: str(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const objLineageContour = defineObject({
  apiName: "LineageContour",
  displayName: "Lineage Contour",
  pluralDisplayName: "Lineage Contours",
  description: "A temporal contour field that tracks lineage and inheritance relationships across candidate individuals and processes.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    contourDimension: int(),
    temporalResolution: dbl(),
    inheritanceDepth: int(),
    renderedAt: ts(),
    isCanonical: bool(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const objValidationArtifact = defineObject({
  apiName: "ValidationArtifact",
  displayName: "Validation Artifact",
  pluralDisplayName: "Validation Artifacts",
  description: "An artifact produced by validation processes including RDF validation, test results, and experiment outcomes.",
  primaryKeyPropertyApiName: "entityId",
  titlePropertyApiName: "entityId",
  implementsInterfaces: interfaceMapping,
  properties: {
    entityId: str(),
    validationType: str(),
    passRate: dbl(),
    totalChecks: int(),
    completedAt: ts(),
    hasFailures: bool(),
    repositoryAnchorId: str(),
    canonicalTargetId: str(),
    ontologyVerificationState: str(),
    validationDigest: { type: "string" as const, sharedPropertyType: sptValidationDigest },
    executionMode: { type: "string" as const, sharedPropertyType: sptExecutionMode },
    egressPermitted: { type: "boolean" as const, sharedPropertyType: sptEgressPermitted },
    governanceStatus: { type: "string" as const, sharedPropertyType: sptGovernanceStatus },
    createdAt: ts(),
    updatedAt: ts(),
  },
});

export const linkProducesCandidate = defineLink({
  apiName: "producesCandidate",
  one: {
    object: objRelationalProcess,
    metadata: {
      apiName: "producedCandidates",
      displayName: "producedCandidates",
      pluralDisplayName: "producedCandidates",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objCandidateIndividual,
    metadata: {
      apiName: "producingProcess",
      displayName: "producingProcess",
      pluralDisplayName: "producingProcess",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "entityId",
});

export const linkObservesCandidate = defineLink({
  apiName: "observesCandidate",
  one: {
    object: objObservationRecord,
    metadata: {
      apiName: "observedCandidates",
      displayName: "observedCandidates",
      pluralDisplayName: "observedCandidates",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objCandidateIndividual,
    metadata: {
      apiName: "observingRecord",
      displayName: "observingRecord",
      pluralDisplayName: "observingRecord",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "entityId",
});

export const linkSupportsCorrespondence = defineLink({
  apiName: "supportsCorrespondence",
  one: {
    object: objObservationRecord,
    metadata: {
      apiName: "supportingCorrespondences",
      displayName: "supportingCorrespondences",
      pluralDisplayName: "supportingCorrespondences",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objEvidenceCorrespondence,
    metadata: {
      apiName: "supportedRecord",
      displayName: "supportedRecord",
      pluralDisplayName: "supportedRecord",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "entityId",
});

export const linkTracksLineage = defineLink({
  apiName: "tracksLineage",
  one: {
    object: objCandidateIndividual,
    metadata: {
      apiName: "trackedContours",
      displayName: "trackedContours",
      pluralDisplayName: "trackedContours",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objLineageContour,
    metadata: {
      apiName: "trackingCandidate",
      displayName: "trackingCandidate",
      pluralDisplayName: "trackingCandidate",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "entityId",
});

export const linkValidatesProcess = defineLink({
  apiName: "validatesProcess",
  one: {
    object: objValidationArtifact,
    metadata: {
      apiName: "validatingArtifacts",
      displayName: "validatingArtifacts",
      pluralDisplayName: "validatingArtifacts",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objRelationalProcess,
    metadata: {
      apiName: "validatedProcess",
      displayName: "validatedProcess",
      pluralDisplayName: "validatedProcess",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "entityId",
});

export const linkToRepositoryAnchor = defineLink({
  apiName: "ripoRelationalOntologyToRepositoryAnchor",
  one: {
    object: extRepositoryAnchor as unknown as ObjectType,
    metadata: {
      apiName: "ripoRelationalOntologyGovernedRecords",
      displayName: "ripoRelationalOntologyGovernedRecords",
      pluralDisplayName: "ripoRelationalOntologyGovernedRecords",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objRelationalProcess,
    metadata: {
      apiName: "repositoryAnchor",
      displayName: "repositoryAnchor",
      pluralDisplayName: "repositoryAnchor",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "repositoryAnchorId",
});

export const linkToCanonicalParent = defineLink({
  apiName: "ripoRelationalOntologyToCanonicalParent",
  one: {
    object: extCanonicalParent as unknown as ObjectType,
    metadata: {
      apiName: "ripoRelationalOntologyDomainItems",
      displayName: "ripoRelationalOntologyDomainItems",
      pluralDisplayName: "ripoRelationalOntologyDomainItems",
      visibility: "NORMAL",
    },
  },
  toMany: {
    object: objRelationalProcess,
    metadata: {
      apiName: "canonicalDomain",
      displayName: "canonicalDomain",
      pluralDisplayName: "canonicalDomain",
      visibility: "NORMAL",
    },
  },
  manyForeignKeyProperty: "canonicalTargetId",
});

export const actionExtractCandidate = defineCreateObjectAction({
  objectType: objCandidateIndividual,
  apiName: "extract-candidate",
  displayName: "Extract Candidate",
  description: "Extract a new model-relative candidate individual from observation records using the relational process.",
  status: "active",
  parameterConfiguration: {
    entityId: reqStr(),
    candidateLabel: reqStr(),
    extractionMethod: reqStr(),
    correspondenceStrength: reqDbl(),
    egressPermitted: reqBool(),
    executionMode: reqChoice(["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"]),
    validationDigest: reqStr(),
    governanceStatus: reqChoice(["admitted", "passed", "recorded", "blocked"]),
    createdAt: reqTs(),
  },
});

export const actionEstablishCorrespondence = defineCreateObjectAction({
  objectType: objEvidenceCorrespondence,
  apiName: "establish-correspondence",
  displayName: "Establish Correspondence",
  description: "Create an evidence-backed correspondence record linking observations to candidate individuals.",
  status: "active",
  parameterConfiguration: {
    entityId: reqStr(),
    correspondenceType: reqStr(),
    evidenceQuality: reqDbl(),
    isReplicable: reqBool(),
    egressPermitted: reqBool(),
    executionMode: reqChoice(["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"]),
    validationDigest: reqStr(),
    governanceStatus: reqChoice(["admitted", "passed", "recorded", "blocked"]),
    createdAt: reqTs(),
  },
});

export const actionRenderLineageContour = defineCreateObjectAction({
  objectType: objLineageContour,
  apiName: "render-lineage-contour",
  displayName: "Render Lineage Contour",
  description: "Generate or update a temporal contour field tracking lineage relationships across candidates.",
  status: "active",
  parameterConfiguration: {
    entityId: reqStr(),
    contourDimension: reqInt(),
    temporalResolution: reqDbl(),
    inheritanceDepth: reqInt(),
    egressPermitted: reqBool(),
    executionMode: reqChoice(["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"]),
    validationDigest: reqStr(),
    governanceStatus: reqChoice(["admitted", "passed", "recorded", "blocked"]),
    createdAt: reqTs(),
  },
});

export const actionRunValidation = defineCreateObjectAction({
  objectType: objValidationArtifact,
  apiName: "run-validation",
  displayName: "Run Validation",
  description: "Execute a validation suite (RDF, SHACL, test, or experiment) and produce a validation artifact.",
  status: "active",
  parameterConfiguration: {
    entityId: reqStr(),
    validationType: reqStr(),
    passRate: reqDbl(),
    totalChecks: reqInt(),
    egressPermitted: reqBool(),
    executionMode: reqChoice(["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"]),
    validationDigest: reqStr(),
    governanceStatus: reqChoice(["admitted", "passed", "recorded", "blocked"]),
    createdAt: reqTs(),
  },
});

export const actionArchiveObservation = defineCreateObjectAction({
  objectType: objObservationRecord,
  apiName: "archive-observation",
  displayName: "Archive Observation",
  description: "Archive a new observation record with source attribution and confidence scoring.",
  status: "active",
  parameterConfiguration: {
    entityId: reqStr(),
    observationSource: reqStr(),
    observationTimestamp: reqTs(),
    rawData: reqStr(),
    egressPermitted: reqBool(),
    executionMode: reqChoice(["VALIDATE_ONLY", "VALIDATE_AND_EXECUTE"]),
    validationDigest: reqStr(),
    governanceStatus: reqChoice(["admitted", "passed", "recorded", "blocked"]),
    createdAt: reqTs(),
  },
});
