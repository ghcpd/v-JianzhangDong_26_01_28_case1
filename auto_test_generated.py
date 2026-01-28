import os
import sys
import traceback
from io import StringIO
from pathlib import Path

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "test_run.log"
CASE_DIR = Path(__file__).parent / "case_after"


def ensure_log_dir():
    LOG_DIR.mkdir(parents=True, exist_ok=True)


def run_unittests_with_coverage():
    """Run unittest discovery in case_after and measure coverage for validator.py.

    Returns:
        dict: {
            'tests_ok': bool,
            'tests_run': int,
            'failures': int,
            'errors': int,
            'coverage_percent': float|None,
            'missing_lines': list|None,
            'stdout': str,
        }
    """
    import unittest

    # Attempt to use coverage if available
    cov = None
    coverage_percent = None
    missing_lines = None
    try:
        import coverage  # type: ignore
    except ImportError:
        coverage = None  # type: ignore

    if coverage is not None:
        cov = coverage.Coverage(source=[str(CASE_DIR)], branch=True, omit=["*/__pycache__/*"])
        cov.start()

    # Run tests
    loader = unittest.TestLoader()
    suite = loader.discover(str(CASE_DIR))
    stream = StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    result = runner.run(suite)

    if cov is not None:
        cov.stop()
        cov.save()
        try:
            # analysis2 returns (filename, statements, excluded, missing, missing_branches)
            filename, statements, excluded, missing, missing_branches = cov.analysis2(str(CASE_DIR / "validator.py"))
            total_statements = len(statements)
            executed = total_statements - len(missing)
            coverage_percent = round((executed / total_statements) * 100, 2) if total_statements else 100.0
            missing_lines = missing
        except Exception:
            # Fallback to report parsing if analysis2 unavailable
            report_io = StringIO()
            cov.report(morfs=[str(CASE_DIR / "validator.py")], file=report_io)
            report_txt = report_io.getvalue()
            # naive parse last line percentage
            try:
                last_line = [ln for ln in report_txt.strip().splitlines() if ln.strip()][-1]
                coverage_percent = float(last_line.split()[3].strip('%'))
            except Exception:
                coverage_percent = None

    return {
        "tests_ok": result.wasSuccessful(),
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "coverage_percent": coverage_percent,
        "missing_lines": missing_lines,
        "stdout": stream.getvalue(),
    }


def verify_low_border_behaviors():
    """Explicitly verify required low-border behaviors."""
    from case_after.validator import Validator, Required, Length, Isbn
    from case_after.library import Book

    checks = []

    # validate_book with empty rules returns True
    v = Validator()
    b = Book("Any", "Author", 2020, "9781718502703")
    checks.append(("validate_book_no_rules", v.validate(b) is True))

    # Required false branch for '' and None
    req = Required(message="Field is required")
    checks.append(("required_blank", req.validate("") is False))
    checks.append(("required_none", req.validate(None) is False))

    # Length false branch (below min and above max)
    length_expr = Length(min=3, max=5, message="Wrong Length")
    checks.append(("length_too_short", length_expr.validate("hi") is False))
    checks.append(("length_too_long", length_expr.validate("toolong") is False))

    # Isbn false branch
    isbn_expr = Isbn(message="Wrong Isbn")
    checks.append(("isbn_invalid", isbn_expr.validate("123") is False))

    all_ok = all(flag for _, flag in checks)
    return all_ok, checks


def main():
    ensure_log_dir()
    summary_lines = []
    overall_pass = True

    try:
        low_ok, low_checks = verify_low_border_behaviors()
    except Exception:
        overall_pass = False
        low_ok = False
        low_checks = [("exception", False)]
        summary_lines.append("Low-border checks raised exception:\n" + traceback.format_exc())

    if not low_ok:
        overall_pass = False
        summary_lines.append("Low-border behavior failures: " + ", ".join(f"{name}={ok}" for name, ok in low_checks))
    else:
        summary_lines.append("Low-border behaviors: PASS")

    try:
        test_result = run_unittests_with_coverage()
    except Exception:
        overall_pass = False
        summary_lines.append("Unit tests raised exception:\n" + traceback.format_exc())
    else:
        if not test_result["tests_ok"]:
            overall_pass = False
            summary_lines.append(
                f"Unittests: FAIL (run={test_result['tests_run']}, failures={test_result['failures']}, errors={test_result['errors']})"
            )
        else:
            summary_lines.append(
                f"Unittests: PASS (run={test_result['tests_run']}, failures={test_result['failures']}, errors={test_result['errors']})"
            )
        cov_pct = test_result.get("coverage_percent")
        if cov_pct is not None:
            if cov_pct < 100.0:
                overall_pass = False
                summary_lines.append(f"Coverage validator.py: FAIL ({cov_pct}%)")
                missing_lines = test_result.get("missing_lines")
                if missing_lines:
                    summary_lines.append(f"Missing lines: {missing_lines}")
            else:
                summary_lines.append(f"Coverage validator.py: PASS (100%)")
        else:
            summary_lines.append("Coverage validator.py: UNKNOWN (coverage module not available)")

        # Attach unittest stdout for debugging
        if test_result.get("stdout"):
            summary_lines.append("\n[unittest output]\n" + test_result["stdout"])

    status = "PASS" if overall_pass else "FAIL"
    summary = f"STATUS: {status}\n" + "\n".join(summary_lines)

    # Write log
    try:
        LOG_FILE.write_text(summary, encoding="utf-8")
    except Exception:
        print("Failed to write log:", file=sys.stderr)
        traceback.print_exc()

    print(summary)
    sys.exit(0 if overall_pass else 1)


if __name__ == "__main__":
    # Ensure case_after is on sys.path for imports when running directly
    sys.path.insert(0, str(CASE_DIR.parent))
    main()
