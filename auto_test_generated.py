#!/usr/bin/env python3
"""
Auto-generated verification script for `case_after`.
Runs unittests, checks coverage of `validator.py`,
verifies specific issue-related behaviors, and writes a summary to logs/test_run.log.
"""
import os
import sys
import io
import json
import traceback
import datetime
import types
import importlib
import unittest
from typing import Tuple, Dict, Any

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CASE_AFTER_DIR = os.path.join(BASE_DIR, "case_after")
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")
VALIDATOR_FILE = os.path.join(CASE_AFTER_DIR, "validator.py")

# Ensure paths
os.makedirs(LOG_DIR, exist_ok=True)
if CASE_AFTER_DIR not in sys.path:
    sys.path.insert(0, CASE_AFTER_DIR)


def _run_unittests() -> Tuple[bool, str, unittest.result.TestResult]:
    """Run unittest discovery within case_after and capture output."""
    loader = unittest.defaultTestLoader
    suite = loader.discover(CASE_AFTER_DIR, pattern="test_*.py")
    buffer = io.StringIO()
    runner = unittest.TextTestRunner(stream=buffer, verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful(), buffer.getvalue(), result


def _analyze_with_coverage() -> Tuple[Dict[str, Any], bool, str, unittest.result.TestResult]:
    """Attempt to run tests under coverage.py. Returns coverage info and test results."""
    import coverage  # type: ignore

    # Track coverage for case_after; we'll focus analysis on validator.py
    cov = coverage.Coverage(source=[CASE_AFTER_DIR])
    cov.start()
    tests_passed, test_output, test_result = _run_unittests()
    cov.stop()
    cov.save()

    filename = os.path.abspath(VALIDATOR_FILE)
    analysis = cov.analysis2(filename)
    # analysis: (filename, statements, excluded, missing, missing_formatted)
    _, statements, _, missing, _ = analysis
    statements_set = set(statements)
    missing_set = set(missing)
    executed_set = statements_set - missing_set
    coverage_percent = 100.0 * len(executed_set) / len(statements_set) if statements_set else 100.0

    return (
        {
            "tool": "coverage",
            "coverage_percent": coverage_percent,
            "statements": sorted(statements_set),
            "missing": sorted(missing_set),
            "executed": sorted(executed_set),
        },
        tests_passed,
        test_output,
        test_result,
    )


def _analyze_with_trace() -> Tuple[Dict[str, Any], bool, str, unittest.result.TestResult]:
    """Fallback: run tests using trace module to compute line coverage for validator.py."""
    import trace

    tracer = trace.Trace(count=True, trace=False)
    tests_passed = False
    test_output = ""
    test_result = None

    def _run():
        nonlocal tests_passed, test_output, test_result
        tests_passed, test_output, test_result = _run_unittests()
        return tests_passed

    tracer.runfunc(_run)
    results = tracer.results()
    counts = results.counts  # dict with (filename, lineno) -> count

    target_file = os.path.abspath(VALIDATOR_FILE)
    executed_lines = {lineno for (fname, lineno), cnt in counts.items() if os.path.abspath(fname) == target_file and cnt > 0}

    # Compute all executable lines (non-empty, non-comment)
    all_lines = []
    with open(target_file, "r", encoding="utf-8") as f:
        for idx, line in enumerate(f, start=1):
            stripped = line.strip()
            if stripped and not stripped.startswith('#'):
                all_lines.append(idx)
    all_lines_set = set(all_lines)
    missing_set = all_lines_set - executed_lines
    coverage_percent = 100.0 * len(executed_lines) / len(all_lines_set) if all_lines_set else 100.0

    return (
        {
            "tool": "trace",
            "coverage_percent": coverage_percent,
            "statements": sorted(all_lines_set),
            "missing": sorted(missing_set),
            "executed": sorted(executed_lines),
        },
        tests_passed,
        test_output,
        test_result,
    )


def _targeted_requirement_checks(executed_lines: set) -> Dict[str, bool]:
    """Verify specific issue-related lines (empty rules, Required/Length/Isbn false branches)."""
    import inspect

    checks = {
        "validate_book_empty_rules_executed": False,
        "required_false_branch_executed": False,
        "length_false_branch_executed": False,
        "isbn_false_branch_executed": False,
    }

    # Map from function name to line numbers where return False (or True for empty rules) reside
    import validator  # noqa: F401
    from validator import Validator, Required, Length, Isbn, Email  # noqa: F401
    from library import Book  # noqa: F401

    # Force execution for safety (even if tests already covered)
    try:
        _ = Validator().validate(Book("Any", "Anon", 2020, "whatever"))
    except Exception:
        pass
    try:
        Required().validate("")
        Required().validate(None)
    except Exception:
        pass
    try:
        Length(min=3, max=5).validate("ab")
        Length(min=3, max=5).validate("abcdef")
    except Exception:
        pass
    try:
        Isbn().validate("not-an-isbn")
    except Exception:
        pass

    source_lines, start_lineno = inspect.getsourcelines(validator)
    # Build a mapping from content patterns to line numbers
    content_to_lines = {}
    for idx, line in enumerate(source_lines, start=start_lineno):
        content_to_lines.setdefault(line.strip(), []).append(idx)

    def first_line_matching(fragment: str) -> int:
        for idx, line in enumerate(source_lines, start=start_lineno):
            if fragment in line:
                return idx
        return -1

    # Identify critical lines
    empty_rules_line = first_line_matching("if len(self.rules) == 0")
    required_false_line = first_line_matching("if string is None or string == ''")
    length_true_line = first_line_matching("if self.min <= len(string) <= self.max")
    isbn_return_true_line = first_line_matching("return True")  # ambiguous, we'll refine below

    # More precise mapping using functions' source
    def get_return_false_lines(func) -> set:
        src, start = inspect.getsourcelines(func)
        lines = set()
        for i, l in enumerate(src, start=start):
            if "return False" in l:
                lines.add(i)
        return lines

    required_false_lines = get_return_false_lines(Required.validate)
    length_false_lines = get_return_false_lines(Length.validate)
    isbn_false_lines = get_return_false_lines(Isbn.validate)

    # Validate_book empty rules return True line collection
    # We'll find the specific return True just after len(self.rules)==0 condition
    validate_book_src, validate_book_start = inspect.getsourcelines(Validator.validate_book)
    empty_rules_return_line = -1
    for i, l in enumerate(validate_book_src, start=validate_book_start):
        if "len(self.rules) == 0" in l:
            # Next non-empty line with return
            for j in range(i + 1, validate_book_start + len(validate_book_src)):
                if j - validate_book_start < len(validate_book_src):
                    ln = validate_book_src[j - validate_book_start]
                    if ln.strip().startswith("return"):
                        empty_rules_return_line = j
                        break
            break

    checks["validate_book_empty_rules_executed"] = empty_rules_return_line in executed_lines if empty_rules_return_line != -1 else False
    checks["required_false_branch_executed"] = any(line in executed_lines for line in required_false_lines)
    checks["length_false_branch_executed"] = any(line in executed_lines for line in length_false_lines)
    checks["isbn_false_branch_executed"] = any(line in executed_lines for line in isbn_false_lines)

    return checks


def main():
    overall_pass = False
    coverage_info = None
    tests_passed = False
    test_output = ""
    test_result_obj = None
    requirement_checks = {}
    error_trace = None

    try:
        try:
            coverage_info, tests_passed, test_output, test_result_obj = _analyze_with_coverage()
        except Exception:
            # coverage may not be installed; fallback to trace
            coverage_info, tests_passed, test_output, test_result_obj = _analyze_with_trace()

        executed_lines = set(coverage_info.get("executed", [])) if coverage_info else set()
        requirement_checks = _targeted_requirement_checks(executed_lines)

        # Recompute executed lines if targeted checks executed additional lines (when using trace)
        # For simplicity, we do not recompute here; requirement checks are used as boolean guards.

        # Determine pass criteria
        coverage_ok = coverage_info is not None and coverage_info.get("coverage_percent", 0) >= 100.0 and len(coverage_info.get("missing", [])) == 0
        reqs_ok = all(requirement_checks.values()) if requirement_checks else False
        overall_pass = bool(tests_passed and coverage_ok and reqs_ok)

    except Exception:
        error_trace = traceback.format_exc()
        overall_pass = False

    # Prepare report
    report = {
        "timestamp": datetime.datetime.now().isoformat(),
        "overall_pass": overall_pass,
        "tests_passed": tests_passed,
        "coverage": coverage_info,
        "requirement_checks": requirement_checks,
        "test_output": test_output,
        "errors": error_trace,
    }

    # Write log
    try:
        with open(LOG_FILE, "w", encoding="utf-8") as logf:
            logf.write(json.dumps(report, indent=2))
            logf.write("\n")
    except Exception as log_exc:
        # As a fallback, print to stdout
        print("Failed to write log:", log_exc)
        print(json.dumps(report, indent=2))

    # Print concise summary to stdout
    print("=== auto_test_generated summary ===")
    print(f"Overall pass: {overall_pass}")
    if coverage_info:
        print(f"Coverage tool: {coverage_info.get('tool')}, percent: {coverage_info.get('coverage_percent'):.2f}%")
        if coverage_info.get("missing"):
            print(f"Missing lines: {coverage_info.get('missing')}")
    print(f"Tests passed: {tests_passed}")
    print(f"Requirement checks: {requirement_checks}")
    if error_trace:
        print("Error trace:\n", error_trace)

    # Exit code for CI compatibility
    sys.exit(0 if overall_pass else 1)


if __name__ == "__main__":
    main()
