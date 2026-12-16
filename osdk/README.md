<!-- Auto-generated from osdk/ontology.mts + osdk/ontology.oac.kotoba. Do not hand-edit. -->
# com-junkawasaki/ripo — Palantir OSDK & Kotoba OaC

- **Ontology RID**: `ri.ontology.main.ontology.com-junkawasaki-ripo-v1`
- **Display Name**: RIPO Relational Informational Process Ontology
- **Verification State**: `hypothesis`
- **Canonical Interface**: `gov.DomainGovernedArtifact` (zero local interface duplication)
- **Canonical Parent Target**: `oac.SekaiShushuDomain`
- **Cross-Ontology Links (2)**: `ripoRelationalOntologyToRepositoryAnchor` -> `gov.RepositoryAnchor`, `ripoRelationalOntologyToCanonicalParent` -> `oac.SekaiShushuDomain`
- **Indexed Markdown Artifacts**: 9 (`osdk/docs-manifest.oac.kotoba`)

## Local ObjectTypes (6)
- `RelationalProcess` (PK: `entityId`) — A finite Markov process that extracts model-relative candidates from observations and records evidence-backed correspondence.
- `ObservationRecord` (PK: `entityId`) — A recorded observation that serves as input to the relational process for candidate extraction.
- `CandidateIndividual` (PK: `entityId`) — A model-relative candidate extracted from observations; does not assert real individuality, aliveness, consciousness, or causal autonomy.
- `EvidenceCorrespondence` (PK: `entityId`) — A record linking observations to candidate individuals with evidence-backed correspondence claims.
- `LineageContour` (PK: `entityId`) — A temporal contour field that tracks lineage and inheritance relationships across candidate individuals and processes.
- `ValidationArtifact` (PK: `entityId`) — An artifact produced by validation processes including RDF validation, test results, and experiment outcomes.
