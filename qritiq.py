"""SQL77 QRITIQ V1.5 sandbox state machine. No production transfers."""
from dataclasses import dataclass
from decimal import Decimal

@dataclass
class Recovery:
    start: int
    due: int
    status: str = "DELAY"

class Qritiq:
    def __init__(self):
        self.recovery = None
        self.last_level = 0
        self.audit = []

    def step(self, level, qe, financial_ok, security_ok, audit_ok):
        if not isinstance(level, int) or level <= self.last_level:
            raise ValueError("levels must strictly increase")
        value = Decimal(str(qe))
        if not value.is_finite() or value < 0:
            raise ValueError("invalid QE")
        if not all(isinstance(x, bool) for x in (financial_ok, security_ok, audit_ok)):
            raise ValueError("verification must be explicit booleans")
        self.last_level = level
        if not (financial_ok and security_ok and audit_ok):
            status = "HOLD_VERIFICATION"
        elif self.recovery:
            if level < self.recovery.due:
                status = "RECOVERING"
            elif level == self.recovery.due and value >= Decimal('101'):
                status = "AUTO_PASS"
                self.recovery = None
            elif level >= self.recovery.due:
                status = "HOLD_RECOVERY"
            else:
                status = "RECOVERING"
        elif level % 12 == 0 and value == Decimal('99.5'):
            self.recovery = Recovery(level, level + 3)
            status = "DELAY"
        elif level % 12 == 0 and value < Decimal('99.5'):
            status = "HOLD_QE"
        elif level % 3 == 0:
            status = "PASS" if value >= Decimal('101') else "RECALIBRATE"
        else:
            status = "CONTINUE"
        record = {'level': level, 'qe': str(value), 'status': status,
                  'financial_ok': financial_ok, 'security_ok': security_ok,
                  'audit_ok': audit_ok, 'recovery_due': self.recovery.due if self.recovery else None}
        self.audit.append(record)
        return record
