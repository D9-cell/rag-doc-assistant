import threading
from datetime import datetime
import os

class ReportWriter:
    """
    Thread-safe utility for writing structured test execution reports.
    """
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self.report_path = "reports/test_execution_report.md"
            self._file_lock = threading.Lock()
            self._init_report()

    def _init_report(self):
        """Initialize the report file with header."""
        os.makedirs("reports", exist_ok=True)
        with self._file_lock:
            with open(self.report_path, 'w') as f:
                f.write("# Test Execution Report\n")
                f.write("Project: Library Management System\n")
                f.write(f"Timestamp: {datetime.now().isoformat()}\n\n")
                f.write("----------------------------------------------------\n\n")

    def write_phase_header(self, phase_letter, phase_name, description):
        """Write a phase header section."""
        with self._file_lock:
            with open(self.report_path, 'a') as f:
                f.write(f"## Phase {phase_letter} — {phase_name}\n")
                f.write("### Description\n")
                f.write(f"{description}\n\n")

    def write_expected_behavior(self, behaviors):
        """Write expected behavior section."""
        with self._file_lock:
            with open(self.report_path, 'a') as f:
                f.write("### Expected Behavior\n")
                for behavior in behaviors:
                    f.write(f"- {behavior}\n")
                f.write("\n")

    def write_results_table(self, headers, rows):
        """Write a results table."""
        with self._file_lock:
            with open(self.report_path, 'a') as f:
                f.write("### Results\n")
                f.write("| " + " | ".join(headers) + " |\n")
                f.write("| " + " | ".join(["-" * len(h) for h in headers]) + " |\n")
                for row in rows:
                    f.write("| " + " | ".join(str(cell) for cell in row) + " |\n")
                f.write("\n")

    def write_summary(self, passed, failed, notes=None):
        """Write a summary section."""
        with self._file_lock:
            with open(self.report_path, 'a') as f:
                f.write("### Summary\n")
                f.write(f"- Passed: {passed}\n")
                f.write(f"- Failed: {failed}\n")
                if notes:
                    f.write(f"- Notes: {notes}\n")
                f.write("\n")
                f.write("----------------------------------------------------\n\n")

    def write_final_verdict(self, pass_rate, critical_failures, production_ready):
        """Write the final verdict section."""
        with self._file_lock:
            with open(self.report_path, 'a') as f:
                f.write("## Final Verdict\n")
                f.write(f"- Overall Pass Rate: {pass_rate}%\n")
                f.write(f"- Critical Failures: {'YES' if critical_failures else 'NO'}\n")
                f.write(f"- Production Ready: {'YES' if production_ready else 'NO'}\n")