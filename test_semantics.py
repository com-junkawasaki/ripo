"""Tests for docs/SEMANTICS.md. None of them needs the network."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from pyshacl import validate
from rdflib import OWL, RDF, RDFS, XSD, Graph, Literal, Namespace

from semantics import (BRIDGE, CONTENT, PINS, PROV, R1, R2, ROOT, TRIALS, align, clashes, closure, dl_issues,
                       load, lost, same_as_trial, sample, to_claims, to_lineage, vocabulary)

EX = Namespace('https://example.org/ripo/claims/')
SH = Namespace('http://www.w3.org/ns/shacl#')
RECORDS = load('results/hypotheses.jsonld')
CLAIMS = to_claims(RECORDS, '2026-12-25T00:00:00Z')
SHAPES = load('ontology/claim-shapes.ttl')


def ask(graph, name, **bind):
    text = (ROOT / f'ontology/queries/{name}.rq').read_text()
    return [tuple(str(v).split('/')[-1] for v in row) for row in graph.query(text, initBindings=bind)]


def failures(graph):
    """(node, kind of constraint) for each violation."""
    _, report, _ = validate(graph, shacl_graph=SHAPES, ont_graph=load('ontology/core.ttl'), inference='none')
    return {(report.value(r, SH.focusNode), str(report.value(r, SH.sourceConstraintComponent)).split('#')[-1])
            for r in report.subjects(RDF.type, SH.ValidationResult)}


class Bridge(unittest.TestCase):
    def test_every_lineage_record_goes_there_and_back(self):
        back = to_lineage(CLAIMS)
        lines = set(RECORDS.subjects(RDF.type, R2.LineageAssertion))
        want = Graph()
        for line in lines:
            want += RECORDS.triples((line, None, None))
        self.assertEqual(len(lines), 125)
        self.assertEqual(set(back), set(want))

    def test_what_is_not_carried(self):
        self.assertEqual(lost(RECORDS, CLAIMS + to_lineage(CLAIMS)),
                         {'IndividuationHypothesis': 148, 'BoundaryRepresentation': 148, 'MembershipAssessment': 288})

    def test_the_result_is_valid_and_asserts_nothing(self):
        self.assertEqual(failures(CLAIMS), set())
        self.assertEqual(ask(CLAIMS, 'asserted'), [])
        self.assertEqual(list(CLAIMS.triples((None, OWL.sameAs, None))), [])
        self.assertEqual(list(CLAIMS.triples((None, BRIDGE.corresponds, None))), [])
        self.assertEqual(list(CLAIMS.triples((None, R1.validAt, None))), [])      # a step is not a time

    def test_only_the_caller_knows_the_time_of_recording(self):
        self.assertEqual({str(o) for o in CLAIMS.objects(None, R1.recordedAt)}, {'2026-12-25T00:00:00+00:00'})
        self.assertEqual(list(RECORDS.triples((None, R1.recordedAt, None))), [])

    def test_the_two_vocabularies_share_no_term_and_no_axiom(self):
        old, new, bridge = load('ontology/core.ttl'), load('vocabulary.jsonld'), load('ontology/bridge.ttl')
        self.assertFalse({s for s in old.subjects()} & {s for s in new.subjects()})
        for p in (OWL.equivalentClass, OWL.equivalentProperty, OWL.sameAs, RDFS.subClassOf, RDFS.subPropertyOf):
            self.assertEqual(list(bridge.triples((None, p, None))), [])
            for s, o in list(old.subject_objects(p)) + list(new.subject_objects(p)):
                self.assertFalse(str(s).startswith(R1) and str(o).startswith(R2) or
                                 str(s).startswith(R2) and str(o).startswith(R1))


class Shapes(unittest.TestCase):
    def broken(self, remove=(), add=()):
        g = load('ontology/claims-example.ttl')
        for t in remove:
            self.assertTrue(list(g.triples(t)))
            g.remove(t)
        g += add
        return failures(g)

    def test_the_example_is_valid(self):
        self.assertEqual(self.broken(), set())

    def test_each_rule_refuses_its_case(self):
        early = Literal('2026-10-01T00:00:00Z', datatype=XSD.dateTime)
        local = Literal('2026-11-01T00:00:00+09:00', datatype=XSD.dateTime)
        cases = [
            ('identity claim', [(EX.open, RDF.predicate, None)], [(EX.open, RDF.predicate, OWL.sameAs)],
             (EX.open, 'NotConstraintComponent')),
            ('claim without an object', [(EX.open, RDF.object, None)], [], (EX.open, 'MinCountConstraintComponent')),
            ('two subjects', [], [(EX.open, RDF.subject, EX.g9)], (EX.open, 'MaxCountConstraintComponent')),
            ('evidence of the wrong kind', [], [(EX.open, R1.supportedBy, EX.reader1)],
             (EX.open, 'ClassConstraintComponent')),
            ('unknown status', [(EX.s1, R1.assessmentStatus, None)], [(EX.s1, R1.assessmentStatus, Literal('true'))],
             (EX.s1, 'InConstraintComponent')),
            ('no time', [(EX.s1, R1.recordedAt, None)], [], (EX.s1, 'MinCountConstraintComponent')),
            ('not UTC', [(EX.s1, R1.recordedAt, None)], [(EX.s1, R1.recordedAt, local)],
             (EX.s1, 'PatternConstraintComponent')),
            ('nobody responsible', [(EX.s1, PROV.wasAttributedTo, None)], [], (EX.s1, 'OrConstraintComponent')),
            ('supported without evidence', [(EX.settled, R1.supportedBy, None)], [], (EX.s1, 'SPARQLConstraintComponent')),
            ('revision of another claim', [(EX.r2, R1.assesses, None)], [(EX.r2, R1.assesses, EX.open)],
             (EX.r2, 'SPARQLConstraintComponent')),
            ('revision before the original', [(EX.r2, R1.recordedAt, None)], [(EX.r2, R1.recordedAt, early)],
             (EX.r2, 'SPARQLConstraintComponent'))]
        for name, remove, add, want in cases:
            with self.subTest(name):
                self.assertEqual(self.broken(remove, add), {want})

    def test_not_supported_and_unresolved_need_no_evidence(self):
        for status in ('not_supported', 'unresolved'):
            add = [(EX.new, RDF.type, R1.Assessment), (EX.new, R1.assesses, EX.open),
                   (EX.new, R1.assessmentStatus, Literal(status)), (EX.new, PROV.wasAttributedTo, EX.reader1),
                   (EX.new, R1.recordedAt, Literal('2026-11-04T00:00:00Z', datatype=XSD.dateTime))]
            self.assertEqual(self.broken((), add), set())


class Questions(unittest.TestCase):
    data = load('ontology/claims-example.ttl')

    def test_unknown_disputed_and_revised_stay_apart(self):
        self.assertEqual(ask(self.data, 'unassessed'), [('open',)])
        self.assertEqual(ask(self.data, 'disputed'), [('disputed',)])
        self.assertEqual(ask(self.data, 'current'), [('disputed', 'not_supported', 'd2'), ('disputed', 'supported', 'd1'),
                                                     ('revised', 'unresolved', 'r2'), ('settled', 'supported', 's1')])

    def test_an_earlier_verdict_can_be_read(self):
        def at(day):
            return ask(self.data, 'as-of', asOf=Literal(f'2026-11-0{day}T12:00:00Z', datatype=XSD.dateTime))
        self.assertEqual(at(1), [('disputed', 'supported'), ('revised', 'supported'), ('settled', 'supported')])
        self.assertEqual(at(3), [('disputed', 'not_supported'), ('disputed', 'supported'),
                                 ('revised', 'unresolved'), ('settled', 'supported')])

    def test_a_claim_is_not_a_fact(self):
        self.assertEqual(ask(self.data, 'asserted'), [])
        stated = Graph() + self.data
        stated.add((EX.g3, BRIDGE.corresponds, EX.g4))
        self.assertEqual(ask(stated, 'asserted'), [('open',)])
        self.assertEqual(ask(closure(self.data + vocabulary()), 'asserted'), [])      # nor after reasoning

    def test_origin(self):
        rows = ask(CLAIMS, 'origin')
        self.assertEqual(len(rows), 125)
        self.assertEqual({r[1:4] for r in rows}, {(
            'urn:ripo:run:654-v02', str(next(RECORDS.objects(None, R2.inputSHA256))), '0.2.0')})


class Owl(unittest.TestCase):
    def names(self, *files):
        return {(why, str(what).split('#')[-1]) for why, what in dl_issues(load(*files))}

    def test_0_1_is_not_dl_because_a_claim_is_a_statement(self):
        prov = {('undeclared class', 'Entity'), ('undeclared class', 'Activity')}
        self.assertEqual(self.names('ontology/core.ttl'), prov | {('reserved word as a class', 'Statement')})
        self.assertEqual(self.names('vocabulary.jsonld'), prov)
        self.assertIn(('reserved word in data', 'subject'), self.names('ontology/core.ttl', 'ontology/example.ttl'))

    def test_clashes_are_found(self):
        def found(*triples):
            g = Graph()
            g += [(EX.A, RDF.type, OWL.Class), (EX.B, RDF.type, OWL.Class), *triples]
            return {(str(x).split('/')[-1], why.split(' ')[0]) for x, why in clashes(closure(g))}
        ab = [(EX.x, RDF.type, EX.A), (EX.x, RDF.type, EX.B)]
        self.assertEqual(found(*ab), set())
        self.assertEqual(found(*ab, (EX.A, OWL.disjointWith, EX.B)), {('x', 'both')})
        self.assertEqual(found((EX.x, RDF.type, OWL.Nothing)), {('x', 'member')})
        self.assertEqual(found((EX.x, OWL.sameAs, EX.y), (EX.x, OWL.differentFrom, EX.y)) & {('x', 'same')}, {('x', 'same')})
        g = Graph().parse(data='''@prefix owl: <http://www.w3.org/2002/07/owl#> . @prefix : <urn:x:> .
            :A a owl:Class . :B a owl:Class . [] a owl:AllDisjointClasses ; owl:members ( :A :B ) . :x a :A, :B . :y a :A .''')
        self.assertEqual({str(x) for x, _ in clashes(closure(g))}, {'urn:x:x'})

    def test_our_records_do_not_clash_and_nothing_becomes_identical(self):
        closed = closure(sample() + vocabulary())
        self.assertEqual(clashes(closed), set())
        self.assertEqual([(s, o) for s, o in closed.subject_objects(OWL.sameAs) if s != o and 'ripo' in str(s)], [])

    def test_lineage_read_as_identity_destroys_the_groups(self):
        self.assertEqual(same_as_trial(), {'hypotheses': 16, 'after_merging': 2, 'clashes': 16})


class Alignment(unittest.TestCase):
    stored = json.loads((ROOT / 'results/semantics/alignment.json').read_text())

    def test_stored_result_belongs_to_the_pins_and_the_trials(self):
        self.assertEqual(self.stored['pins'], {k: v['sha256'] for k, v in PINS.items()})
        self.assertEqual(list(self.stored['trials']), list(TRIALS))
        self.assertEqual([v['added'] for v in self.stored['trials'].values()],
                         [[[str(x) for x in a] for a in axioms] for axioms in TRIALS.values()])
        self.assertEqual(self.stored['triples']['sample'], len(sample()))
        self.assertEqual(self.stored['lineage_as_identity'], same_as_trial())

    def test_the_candidates_are_those_of_the_bridge(self):
        annotated = {(s, o) for s, o in load('ontology/bridge.ttl').subject_objects(BRIDGE.candidate)}
        self.assertEqual(annotated, {(s, o) for s, _, o in TRIALS['the candidates of bridge.ttl as subclasses']})
        self.assertIn((R1.InformationRecord, CONTENT), annotated)

    def test_outcomes(self):
        got = {k: v['clashes'] for k, v in self.stored['trials'].items()}
        self.assertEqual(got, dict(zip(TRIALS, (0, 0, 2, 16, 1, 2, 1, 0))))
        self.assertEqual({v['sameAs_between_records'] for v in self.stored['trials'].values()}, {0})

    def test_a_changed_file_is_refused(self):
        with TemporaryDirectory() as folder:
            for name in PINS:
                (Path(folder) / name).write_text('# other')
            self.assertRaisesRegex(ValueError, 'not the pinned file', align, folder)


if __name__ == '__main__':
    unittest.main()
