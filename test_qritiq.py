from qritiq import Qritiq
import pytest

def test_recovery_success():
    q=Qritiq()
    assert q.step(12,'99.5',True,True,True)['status']=='DELAY'
    assert q.step(13,'100',True,True,True)['status']=='RECOVERING'
    assert q.step(14,'100.5',True,True,True)['status']=='RECOVERING'
    assert q.step(15,'101',True,True,True)['status']=='AUTO_PASS'
    assert q.recovery is None

def test_recovery_fail_closed():
    q=Qritiq();q.step(12,'99.5',True,True,True)
    assert q.step(15,'100.9',True,True,True)['status']=='HOLD_RECOVERY'
    assert q.step(16,'102',True,True,True)['status']=='HOLD_RECOVERY'

def test_financial_security_audit_gates():
    for gates in [(False,True,True),(True,False,True),(True,True,False)]:
        q=Qritiq();q.step(12,'99.5',True,True,True)
        assert q.step(15,'105',*gates)['status']=='HOLD_VERIFICATION'

def test_no_double_level():
    q=Qritiq();q.step(12,'99.5',True,True,True)
    with pytest.raises(ValueError):q.step(12,'101',True,True,True)

def test_nonfinite_rejected():
    with pytest.raises(ValueError):Qritiq().step(12,'NaN',True,True,True)

def test_regular_third_level():
    assert Qritiq().step(3,'101',True,True,True)['status']=='PASS'

def test_below_minimum():
    assert Qritiq().step(12,'99.4',True,True,True)['status']=='HOLD_QE'

def test_audit_log():
    q=Qritiq();q.step(12,'99.5',True,True,True)
    assert len(q.audit)==1 and q.audit[0]['recovery_due']==15
