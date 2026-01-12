from typing import List, Dict, Any
from datetime import datetime


class TestReport:
    def __init__(self):
        self.phases: Dict[str, PhaseReport] = {}
        self.start_time = datetime.now()
        self.end_time = None
        
    def add_phase(self, phase_name: str, phase_report: 'PhaseReport'):
        self.phases[phase_name] = phase_report
    
    def finalize(self):
        self.end_time = datetime.now()
    
    def total_tests(self) -> int:
        return sum(phase.total_tests() for phase in self.phases.values())
    
    def total_passed(self) -> int:
        return sum(phase.total_passed() for phase in self.phases.values())
    
    def total_failed(self) -> int:
        return sum(phase.total_failed() for phase in self.phases.values())
    
    def critical_failures(self) -> int:
        return sum(phase.critical_failures() for phase in self.phases.values())
    
    def all_critical_passed(self) -> bool:
        return self.critical_failures() == 0
    
    def duration(self) -> float:
        if self.end_time:
            return (self.end_time - self.start_time).total_seconds()
        return 0.0


class PhaseReport:
    def __init__(self, name: str):
        self.name = name
        self.results: List[Dict[str, Any]] = []
    
    def add_result(self, result: Dict[str, Any]):
        self.results.append(result)
    
    def total_tests(self) -> int:
        return len(self.results)
    
    def total_passed(self) -> int:
        return sum(1 for r in self.results if r.get("passed", False))
    
    def total_failed(self) -> int:
        return sum(1 for r in self.results if not r.get("passed", False))
    
    def critical_failures(self) -> int:
        return sum(1 for r in self.results if not r.get("passed", False) and r.get("critical", False))


def create_result_dict(test_id: str, name: str, passed: bool, message: str, critical: bool = False, **kwargs) -> Dict[str, Any]:
    """Create a standardized result dictionary."""
    return {
        "test_id": test_id,
        "name": name,
        "passed": passed,
        "message": message,
        "critical": critical,
        **kwargs
    }
