"""
Auto-generated test verification script
Verifies that all modifications made in case_after fully satisfy the provided issue requirements.
"""

import os
import sys
import subprocess
import re
from datetime import datetime


def create_logs_directory():
    """Create logs directory if it doesn't exist"""
    logs_dir = os.path.join(os.path.dirname(__file__), "logs")
    if not os.path.exists(logs_dir):
        os.makedirs(logs_dir)
    return logs_dir


def write_log(log_file, message):
    """Write message to log file and print to console"""
    print(message)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(message + '\n')


def run_tests_with_coverage(test_dir, log_file):
    """Run tests with coverage and return coverage percentage"""
    write_log(log_file, f"\n{'='*70}")
    write_log(log_file, f"Running tests with coverage in: {test_dir}")
    write_log(log_file, f"{'='*70}\n")
    
    # Change to test directory
    original_dir = os.getcwd()
    os.chdir(test_dir)
    
    try:
        # Run coverage
        write_log(log_file, "Executing: coverage run -m pytest test_validator.py -v")
        result = subprocess.run(
            [sys.executable, "-m", "coverage", "run", "-m", "pytest", "test_validator.py", "-v"],
            capture_output=True,
            text=True
        )
        
        write_log(log_file, "\nTest Output:")
        write_log(log_file, result.stdout)
        if result.stderr:
            write_log(log_file, "Errors/Warnings:")
            write_log(log_file, result.stderr)
        
        # Get coverage report
        write_log(log_file, "\nGenerating coverage report...")
        coverage_result = subprocess.run(
            [sys.executable, "-m", "coverage", "report", "-m", "--include=validator.py"],
            capture_output=True,
            text=True
        )
        
        write_log(log_file, "\nCoverage Report:")
        write_log(log_file, coverage_result.stdout)
        
        # Extract coverage percentage
        coverage_match = re.search(r'TOTAL\s+\d+\s+\d+\s+(\d+)%', coverage_result.stdout)
        if coverage_match:
            coverage_pct = int(coverage_match.group(1))
            write_log(log_file, f"\n>>> Coverage: {coverage_pct}%")
            return coverage_pct, result.returncode == 0
        else:
            write_log(log_file, "\nWarning: Could not extract coverage percentage")
            return None, result.returncode == 0
            
    except Exception as e:
        write_log(log_file, f"\nError during test execution: {str(e)}")
        return None, False
    finally:
        os.chdir(original_dir)


def verify_new_test_cases(test_file, log_file):
    """Verify that new test cases exist for uncovered scenarios"""
    write_log(log_file, f"\n{'='*70}")
    write_log(log_file, "Verifying new test cases exist...")
    write_log(log_file, f"{'='*70}\n")
    
    required_tests = [
        "test_validate_book_empty_rules",
        "test_required_false_return",
        "test_length_false_return",
        "test_isbn_false_return"
    ]
    
    with open(test_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    found_tests = []
    missing_tests = []
    
    for test_name in required_tests:
        if f"def {test_name}" in content:
            found_tests.append(test_name)
            write_log(log_file, f"✓ Found: {test_name}")
        else:
            missing_tests.append(test_name)
            write_log(log_file, f"✗ Missing: {test_name}")
    
    return len(missing_tests) == 0, found_tests, missing_tests


def main():
    """Main verification function"""
    # Create logs directory
    logs_dir = create_logs_directory()
    log_file = os.path.join(logs_dir, "test_run.log")
    
    # Clear previous log
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write(f"Test Verification Run - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write("="*70 + "\n\n")
    
    write_log(log_file, "AUTOMATED TEST VERIFICATION")
    write_log(log_file, "Verifying that case_after satisfies all issue requirements\n")
    
    # Define paths
    script_dir = os.path.dirname(os.path.abspath(__file__))
    case_before_dir = os.path.join(script_dir, "case_before")
    case_after_dir = os.path.join(script_dir, "case_after")
    
    # Verification criteria
    all_checks_passed = True
    verification_results = []
    
    # Check 1: Verify new test cases exist
    write_log(log_file, "CHECK 1: Verify new test cases for uncovered scenarios")
    test_file = os.path.join(case_after_dir, "test_validator.py")
    tests_exist, found_tests, missing_tests = verify_new_test_cases(test_file, log_file)
    
    if tests_exist:
        write_log(log_file, f"\n✓ PASS: All {len(found_tests)} required test cases found")
        verification_results.append(("New test cases exist", "PASS"))
    else:
        write_log(log_file, f"\n✗ FAIL: Missing {len(missing_tests)} required test cases")
        all_checks_passed = False
        verification_results.append(("New test cases exist", "FAIL"))
    
    # Check 2: Run tests on case_before
    write_log(log_file, "\n\nCHECK 2: Measure coverage in case_before (baseline)")
    before_coverage, before_tests_pass = run_tests_with_coverage(case_before_dir, log_file)
    
    if before_coverage is not None:
        write_log(log_file, f"\n✓ case_before coverage: {before_coverage}%")
        verification_results.append((f"case_before coverage: {before_coverage}%", "INFO"))
    else:
        write_log(log_file, "\n✗ Could not measure case_before coverage")
    
    # Check 3: Run tests on case_after
    write_log(log_file, "\n\nCHECK 3: Measure coverage in case_after (after modifications)")
    after_coverage, after_tests_pass = run_tests_with_coverage(case_after_dir, log_file)
    
    if after_coverage is not None:
        write_log(log_file, f"\n✓ case_after coverage: {after_coverage}%")
        verification_results.append((f"case_after coverage: {after_coverage}%", "INFO"))
    else:
        write_log(log_file, "\n✗ Could not measure case_after coverage")
        all_checks_passed = False
    
    # Check 4: Verify coverage improvement
    write_log(log_file, "\n\nCHECK 4: Verify coverage improvement")
    if before_coverage is not None and after_coverage is not None:
        improvement = after_coverage - before_coverage
        write_log(log_file, f"Coverage improvement: {improvement}% ({before_coverage}% → {after_coverage}%)")
        
        if after_coverage == 100:
            write_log(log_file, "✓ PASS: Full coverage (100%) achieved!")
            verification_results.append(("Full coverage achieved", "PASS"))
        elif after_coverage > before_coverage:
            write_log(log_file, f"✓ PASS: Coverage improved by {improvement}%")
            verification_results.append((f"Coverage improved by {improvement}%", "PASS"))
            if after_coverage < 100:
                write_log(log_file, f"⚠ WARNING: Coverage is {after_coverage}%, not yet 100%")
                verification_results.append(("100% coverage", "PARTIAL"))
        else:
            write_log(log_file, "✗ FAIL: Coverage did not improve")
            all_checks_passed = False
            verification_results.append(("Coverage improvement", "FAIL"))
    else:
        write_log(log_file, "✗ FAIL: Could not compare coverage")
        all_checks_passed = False
        verification_results.append(("Coverage comparison", "FAIL"))
    
    # Check 5: Verify all tests pass
    write_log(log_file, "\n\nCHECK 5: Verify all tests pass in case_after")
    if after_tests_pass:
        write_log(log_file, "✓ PASS: All tests in case_after pass successfully")
        verification_results.append(("All tests pass", "PASS"))
    else:
        write_log(log_file, "✗ FAIL: Some tests failed in case_after")
        all_checks_passed = False
        verification_results.append(("All tests pass", "FAIL"))
    
    # Final summary
    write_log(log_file, f"\n\n{'='*70}")
    write_log(log_file, "FINAL VERIFICATION SUMMARY")
    write_log(log_file, f"{'='*70}\n")
    
    for check, status in verification_results:
        write_log(log_file, f"{status:8} | {check}")
    
    write_log(log_file, f"\n{'='*70}")
    if all_checks_passed and after_coverage == 100:
        write_log(log_file, "OVERALL RESULT: ✓✓✓ PASS - All requirements fully satisfied ✓✓✓")
        write_log(log_file, "- Full coverage (100%) achieved")
        write_log(log_file, "- All new test cases added for uncovered scenarios")
        write_log(log_file, "- validate_book empty rules covered")
        write_log(log_file, "- Required, Length, Isbn false returns covered")
        exit_code = 0
    elif all_checks_passed:
        write_log(log_file, "OVERALL RESULT: ⚠ PARTIAL PASS - Some requirements satisfied")
        write_log(log_file, f"- Coverage improved but not yet 100% (current: {after_coverage}%)")
        exit_code = 1
    else:
        write_log(log_file, "OVERALL RESULT: ✗✗✗ FAIL - Requirements not fully satisfied ✗✗✗")
        write_log(log_file, "- Please review the failed checks above")
        exit_code = 1
    
    write_log(log_file, f"{'='*70}\n")
    write_log(log_file, f"Log file saved to: {log_file}")
    
    return exit_code


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
