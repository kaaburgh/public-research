"""PR #9 N1/N2 regression inversions. No changes to parser grammar."""
import unittest
from unittest.mock import patch
import checker, pilot
from checker import Checker, digest
from test_v032_addendum import A, B, pair, comp, summ, receipt, accepted
from v03_fixtures import *

class InternalFailure(unittest.TestCase):
    def test_nested_internal_error_preserves_other_role(self):
        a=fv([target_file(t,False,wrap='lzma') for t in TARGETS],size=0x10000)
        original=Checker.sections
        def injected(self,s,off,n,owner,depth):
            if self.rom==a and s>0:
                self.at('sections',s,off)
                raise IndexError('private/path not for receipt')
            return original(self,s,off,n,owner,depth)
        try:
            with patch.object(Checker,'sections',injected):
                r=pair(a,B)
        except Exception as e:
            self.fail('internal checker exception escaped: '+type(e).__name__)
        q=r['diagnostics']['a']
        self.assertEqual(q.get('error'),'internal_IndexError')
        self.assertEqual(q.get('error_kind'),'internal_checker_error')
        self.assertEqual((q.get('stage'),q.get('stream'),q.get('offset')),('sections',1,0))
        self.assertEqual(q['lineage'][0]['sha256'],digest(a))
        self.assertEqual(q['lineage'][1]['parent_stream'],0)
        self.assertNotIn('private/path',str(q))
        self.assertEqual(r['diagnostics']['b'].get('coverage'),'leaf_conditional')
        for row in r['results']:
            self.assertEqual(set(row['selection']),{'b'})
            self.assertEqual(comp(r,row['id'],'C6')['verdict'],'BLOCKED')
        self.assertTrue(accepted(receipt(r)))
        self.assertEqual(summ(r)['P2-47_full'],'not_evaluated')
        r['summary']=summ(r); self.assertEqual(pilot.exit_code(r),2)
    def test_structural_error_not_internal_error(self):
        bad=fv([ffs(GUIDS['SB-001'].bytes_le,2,stream(lzma_sec(b'\x03\x00\x00\x19')))])
        r=pair(bad,B); q=r['diagnostics']['a']
        self.assertEqual(q.get('error'),'section_size')
        self.assertNotEqual(q.get('error_kind'),'internal_checker_error')

class HistoricalAggregation(unittest.TestCase):
    def test_missing_target_cannot_hide_refutation(self):
        b=fv([target_file(t,True,b'D') for t in TARGETS if t!='SB-001'],size=0x10000)
        r=pair(A,b); s=summ(r)
        self.assertEqual(comp(r,'SB-001','C1')['verdict'],'BLOCKED')
        self.assertEqual(s['P2-47_by_target'],{'SB-001':'not_evaluated','SB-002':'conditional_refutation','SB-003':'conditional_refutation'})
        self.assertEqual(s['P2-47_full'],'conditional_refutation')
        self.assertTrue(accepted(receipt(r)))
        r['summary']=s; self.assertEqual(pilot.exit_code(r),2)
    def test_equivalent_class_measured_refutation_not_hidden(self):
        b=fv([target_file(t,True,b'D') for t in TARGETS]+[target_file('SB-001',True,b'D')],size=0x10000)
        r=pair(A,b); s=summ(r)
        self.assertEqual(comp(r,'SB-001','C1')['verdict'],'FAIL')
        self.assertEqual(comp(r,'SB-001','C6')['verdict'],'FAIL')
        self.assertEqual(s['P2-47_by_target']['SB-001'],'conditional_refutation')
        self.assertEqual(s['P2-47_full'],'conditional_refutation')
        self.assertTrue(accepted(receipt(r)))
    def test_missing_target_without_refutation(self):
        b=fv([target_file(t,True) for t in TARGETS if t!='SB-001'],size=0x10000)
        s=summ(pair(A,b))
        self.assertEqual(s['P2-47_by_target'],{'SB-001':'not_evaluated','SB-002':'partial_not_established','SB-003':'partial_not_established'})
        self.assertEqual(s['P2-47_full'],'partial_not_established')
    def test_all_unmeasured(self):
        s=summ(pilot.evaluate({},{}))
        self.assertEqual(s['P2-47_by_target'],{t:'not_evaluated' for t in TARGETS})
        self.assertEqual(s['P2-47_full'],'not_evaluated')
    def test_refutation_strength_and_order(self):
        statuses={'a':'not_evaluated','b':'conditional_refutation','c':'refuted_within_supported_grammar'}
        self.assertEqual(pilot.aggregate_historical(statuses),'refuted_within_supported_grammar')
        self.assertEqual(pilot.aggregate_historical(dict(reversed(list(statuses.items())))),'refuted_within_supported_grammar')
    def test_per_target_status_is_validated(self):
        r=receipt(pair(A,B)); self.assertTrue(accepted(r))
        r['summary']['P2-47_by_target']['SB-001']='conditional_refutation'
        self.assertFalse(accepted(r))

if __name__=='__main__': unittest.main()
