"""Bridge from 0.2 records to 0.1 claims, and OWL checks, for docs/SEMANTICS.md.

    python semantics.py fetch DIR     # download the pinned ontologies
    python semantics.py align DIR     # test alignments, write results/semantics
"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

import owlrl
from rdflib import OWL, RDF, RDFS, XSD, BNode, Graph, Literal, Namespace, URIRef
from rdflib.collection import Collection

ROOT = Path(__file__).parent
R1 = Namespace('https://example.org/ripo/0.1#')
R2 = Namespace('https://example.org/ripo-experimental/0.2#')
BRIDGE = Namespace('https://example.org/ripo/bridge/1#')
PROV = Namespace('http://www.w3.org/ns/prov#')
BFO = Namespace('http://purl.obolibrary.org/obo/BFO_')
CCO = Namespace('https://www.commoncoreontologies.org/')
PINS = json.loads((ROOT / 'research/semantics/imports.v1.json').read_text())['files']


def load(*names):
    g = Graph()
    for name in names:
        g.parse(ROOT / name, format='json-ld' if name.endswith('.jsonld') else 'turtle')
    return g


# --- 0.2 lineage records and 0.1 claims ------------------------------------
def to_claims(source, recorded_at):
    """One claim, one piece of evidence and one assessment for each lineage
    record. `recorded_at` comes from the caller: 0.2 does not hold it."""
    out = Graph()
    for line in source.subjects(RDF.type, R2.LineageAssertion):
        claim, evidence, verdict = (URIRef(f'{line}:{part}') for part in ('claim', 'evidence', 'assessment'))
        run = source.value(line, PROV.wasGeneratedBy)
        out += [(claim, RDF.type, R1.Claim), (claim, RDF.subject, source.value(line, R2.sourceHypothesis)),
                (claim, RDF.predicate, BRIDGE.corresponds), (claim, RDF.object, source.value(line, R2.targetHypothesis)),
                (claim, R1.supportedBy, evidence), (claim, PROV.wasDerivedFrom, line),
                (evidence, RDF.type, R1.Evidence), (evidence, PROV.value, source.value(line, R2.evidenceJSON)),
                (evidence, PROV.wasGeneratedBy, run),
                (verdict, RDF.type, R1.Assessment), (verdict, R1.assesses, claim),
                (verdict, R1.assessmentStatus, Literal('supported')), (verdict, PROV.wasGeneratedBy, run),
                (verdict, R1.recordedAt, Literal(recorded_at, datatype=XSD.dateTime))]
        out += source.triples((run, None, None))
    return out


def to_lineage(claims):
    """The way back, for claims that came from a lineage record."""
    out = Graph()
    for claim, _, line in claims.triples((None, PROV.wasDerivedFrom, None)):
        evidence = claims.value(claim, R1.supportedBy)
        text = claims.value(evidence, PROV.value)
        out += [(line, RDF.type, R2.LineageAssertion), (line, R2.sourceHypothesis, claims.value(claim, RDF.subject)),
                (line, R2.targetHypothesis, claims.value(claim, RDF.object)), (line, R2.evidenceJSON, text),
                (line, R2.correspondenceKind, Literal(json.loads(text)['kind'])),
                (line, PROV.wasGeneratedBy, claims.value(evidence, PROV.wasGeneratedBy))]
    return out


def lost(source, back):
    """Type -> number of 0.2 records that the bridge does not carry."""
    out = {}
    for s, t in source.subject_objects(RDF.type):
        if any(triple not in back for triple in source.triples((s, None, None))):
            out[t.split('#')[-1]] = out.get(t.split('#')[-1], 0) + 1
    return out


# --- OWL -------------------------------------------------------------------
RESERVED = tuple(str(n) for n in (RDF, RDFS, OWL, XSD))
USABLE = {OWL.Thing, OWL.Nothing, RDFS.Literal, OWL.topObjectProperty, OWL.topDataProperty,
          RDFS.label, RDFS.comment, RDFS.seeAlso, RDFS.isDefinedBy, OWL.versionInfo}


def dl_issues(g):
    """Some reasons why a graph is not OWL 2 DL: reserved words used as classes
    or in data, and terms used without a declaration. Empty is not a proof."""
    issues = set()
    declared = {s for t in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty, OWL.AnnotationProperty,
                            RDFS.Datatype) for s in g.subjects(RDF.type, t)}
    for s, p, o in g:
        classes = {RDFS.subClassOf: (s, o), RDFS.domain: (o,), OWL.disjointWith: (s, o), RDF.type: (o,)}.get(p, ())
        for c in classes:
            if isinstance(c, URIRef) and c not in USABLE and c not in declared:
                if not str(c).startswith(RESERVED):
                    issues.add(('undeclared class', c))
                elif p != RDF.type:
                    issues.add(('reserved word as a class', c))
        if str(p).startswith(str(RDF)) and p not in (RDF.type, RDF.first, RDF.rest):
            issues.add(('reserved word in data', p))
        elif not str(p).startswith(RESERVED) and p not in declared:
            issues.add(('undeclared property', p))
    return issues


def closure(g):
    """All OWL 2 RL consequences. Sound, and incomplete for full OWL 2 DL."""
    out = Graph() + g
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(out)
    return out


def clashes(closed):
    """Contradictions that show in a closed graph, as (thing, reason) pairs."""
    pairs = set(closed.subject_objects(OWL.disjointWith))
    for group in closed.subjects(RDF.type, OWL.AllDisjointClasses):
        members = list(Collection(closed, closed.value(group, OWL.members)))
        pairs |= {(a, b) for a in members for b in members if a != b}
    out = {(x, 'member of the empty class') for x in closed.subjects(RDF.type, OWL.Nothing)}
    for a, b in pairs:
        out |= {(x, f'both {min(a, b)} and {max(a, b)}') for x in closed.subjects(RDF.type, a)
                if (x, RDF.type, b) in closed}
    out |= {(s, 'same and different') for s, o in closed.subject_objects(OWL.differentFrom)
            if s == o or (s, OWL.sameAs, o) in closed}
    for prop in closed.subjects(RDF.type, OWL.FunctionalProperty):
        for s in set(closed.subjects(prop)):
            if len({o.toPython() for o in closed.objects(s, prop) if isinstance(o, Literal)}) > 1:
                out.add((s, f'two values of {prop}'))
    return out


# --- alignment -------------------------------------------------------------
PROCESS, ROLE, FIAT_SURFACE, CONTENT = BFO['0000015'], BFO['0000023'], BFO['0000146'], CCO.ont00000958
RECORDS = (R2.IndividuationHypothesis, R2.MembershipAssessment, R2.BoundaryRepresentation, R2.LineageAssertion,
           R1.InformationRecord, R1.RoleLabel)
CANDIDATES = [(c, RDFS.subClassOf, CONTENT) for c in RECORDS] + [
    (R2.ExtractionRun, RDFS.subClassOf, PROCESS), (R1.ObservationProcess, RDFS.subClassOf, PROCESS)]
TRIALS = {
    'nothing added': [],
    'the candidates of bridge.ttl as subclasses': CANDIDATES,
    'and a role label is a BFO role': CANDIDATES + [(R1.RoleLabel, RDFS.subClassOf, ROLE)],
    'and a hypothesis is a BFO process': CANDIDATES + [(R2.IndividuationHypothesis, RDFS.subClassOf, PROCESS)],
    'and a boundary representation is a fiat surface': CANDIDATES + [
        (R2.BoundaryRepresentation, RDFS.subClassOf, FIAT_SURFACE)],
    'and a participation record is a BFO process': CANDIDATES + [
        (R1.EndpointParticipation, RDFS.subClassOf, PROCESS)],
    'and a run is a record': CANDIDATES + [(R2.ExtractionRun, RDFS.subClassOf, CONTENT)],
    'a role label is a BFO role, alone': [(R1.RoleLabel, RDFS.subClassOf, ROLE)]}


def sample():
    """Every hypothesis, lineage record and run of the split and merge example,
    its first membership and contour, and the 0.1 examples."""
    full, g = load('results/hypotheses.jsonld'), Graph()
    chosen = set(full.subjects(RDF.type, R2.ExtractionRun))
    for kind in (R2.IndividuationHypothesis, R2.LineageAssertion, R2.MembershipAssessment, R2.BoundaryRepresentation):
        found = sorted(s for s in full.subjects(RDF.type, kind) if ':split_merge:' in s)
        chosen |= set(found if kind in (R2.IndividuationHypothesis, R2.LineageAssertion) else found[:1])
    for s in chosen:
        g += full.triples((s, None, None))
    return g + load('ontology/example.ttl', 'ontology/claims-example.ttl')


def vocabulary():
    return load('vocabulary.jsonld', 'ontology/core.ttl', 'ontology/bridge.ttl')


def same_as_trial():
    """What follows if each lineage record is read as identity."""
    g = sample() + vocabulary()
    lines = list(g.subjects(RDF.type, R2.LineageAssertion))
    g += [(g.value(x, R2.sourceHypothesis), OWL.sameAs, g.value(x, R2.targetHypothesis)) for x in lines]
    g.add((R2.observationStep, RDF.type, OWL.FunctionalProperty))
    closed = closure(g)
    groups = set(g.subjects(RDF.type, R2.IndividuationHypothesis))
    apart, left = set(groups), 0
    while apart:
        first = apart.pop()
        apart -= set(closed.objects(first, OWL.sameAs))
        left += 1
    return dict(hypotheses=len(groups), after_merging=left, clashes=len(clashes(closed)))


def align(folder):
    outside = Graph()
    for name, pin in PINS.items():
        data = (Path(folder) / name).read_bytes()
        if sha256(data).hexdigest() != pin['sha256']:
            raise ValueError(f'{name} is not the pinned file')
        outside.parse(data=data.decode(), format='turtle')
    base, trials = sample() + vocabulary() + outside, {}
    ours = {s for s in sample().subjects() if not isinstance(s, BNode)}
    plain = None
    for name, axioms in TRIALS.items():
        g = Graph() + base
        g += axioms
        closed = closure(g)
        types = {(s, t) for s in ours for t in closed.objects(s, RDF.type) if isinstance(t, URIRef)}
        plain = types if plain is None else plain
        found = sorted(clashes(closed))
        trials[name] = dict(added=[[str(v) for v in a] for a in axioms], clashes=len({x for x, _ in found}), first=[str(v) for v in found[0]] if found else None,
                            new_types=sorted({str(t) for _, t in types - plain}),
                            sameAs_between_records=sum(1 for s, o in closed.subject_objects(OWL.sameAs)
                                                       if s != o and s in ours and o in ours))
    return dict(pins={k: v['sha256'] for k, v in PINS.items()}, reasoner=f'owlrl {owlrl.__version__}, OWL 2 RL rules',
                triples=dict(sample=len(sample()), outside=len(outside)), trials=trials, lineage_as_identity=same_as_trial())


if __name__ == '__main__':
    command, directory = sys.argv[1:]
    if command == 'fetch':
        Path(directory).mkdir(parents=True, exist_ok=True)
        for file, pin in PINS.items():
            body = urlopen(Request(pin['url'], headers={'Accept': pin.get('accept', '*/*')}), timeout=60).read()
            if sha256(body).hexdigest() != pin['sha256']:
                sys.exit(f'{file}: the content has changed')
            (Path(directory) / file).write_bytes(body)
    elif command == 'align':
        target = ROOT / 'results/semantics/alignment.json'
        target.write_text(json.dumps(align(directory), indent=1) + '\n')
        print(target)
    else:
        sys.exit(__doc__)
