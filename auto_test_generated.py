import os
import sys
import logging
import unittest
import subprocess
import traceback
from typing import Tuple

LOG_DIR = os.path.join(os.path.dirname(__file__), "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
CASE_AFTER_DIR = os.path.join(PROJECT_ROOT, "case_after")
VALIDATOR_FILE = os.path.join(CASE_AFTER_DIR, "validator.py")


def setup_logger() -> logging.Logger:
    os.makedirs(LOG_DIR, exist_ok=True)
    logger = logging.getLogger("auto_test")
    logger.setLevel(logging.INFO)
    # Avoid duplicate handlers if re-run
    if not logger.handlers:
        fh = logging.FileHandler(LOG_FILE, mode='w', encoding='utf-8')
        sh = logging.StreamHandler(sys.stdout)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
        fh.setFormatter(formatter)
        sh.setFormatter(formatter)
        logger.addHandler(fh)
        logger.addHandler(sh)
    return logger


def ensure_coverage(logger: logging.Logger):
    try:
        import coverage  # type: ignore
        return coverage
    except ImportError:
        logger.info("coverage not installed; installing via pip...")
        result = subprocess.run([sys.executable, "-m", "pip", "install", "coverage"], capture_output=True, text=True)
        if result.returncode != 0:
            logger.error("Failed to install coverage: %s", result.stderr)
            raise
        import coverage  # type: ignore
        return coverage


def run_tests_with_coverage(logger: logging.Logger) -> Tuple[bool, float, list]:
    coverage = ensure_coverage(logger)
    sys.path.insert(0, CASE_AFTER_DIR)
    cov = coverage.Coverage(source=[CASE_AFTER_DIR])
    cov.start()
    suite = unittest.defaultTestLoader.discover(CASE_AFTER_DIR)
    runner = unittest.TextTestRunner(stream=sys.stdout, verbosity=2)
    result = runner.run(suite)
    cov.stop()
    cov.save()

    try:
        filename, statements, excluded, missing, missing_formatted = cov.analysis2(VALIDATOR_FILE)
        covered = len(statements) - len(missing)
        pct = 100.0 * covered / len(statements) if statements else 100.0
    except Exception:
        logger.error("Failed to analyze coverage:")
        logger.error(traceback.format_exc())
        pct = 0.0
        missing = []

    return result.wasSuccessful(), pct, missing


def main():
    logger = setup_logger()
    try:
        success, pct, missing = run_tests_with_coverage(logger)
        passed = success and pct == 100.0
        summary = {
            "tests_passed": success,
            "validator_coverage_pct": pct,
            "missing_lines": missing,
            "passed": passed,
        }
        if passed:
            logger.info("✅ PASS: All tests passed and validator coverage is 100%%")
        else:
            logger.error("❌ FAIL: Tests or coverage requirements not met")
        logger.info("Summary: %s", summary)
        if not passed:
            sys.exit(1)
    except Exception as e:
        logger.error("❌ Exception during test run: %s", e)
        logger.error(traceback.format_exc())
        sys.exit(1)


if __name__ == "__main__":
    main()
