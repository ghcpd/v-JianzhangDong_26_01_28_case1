#!/usr/bin/env python
"""
Automated test script to verify validator coverage issue fix.
Tests whether empty rules and false return values are properly handled.

Usage:
    python auto_test.py case_after
    python auto_test.py case_before
"""

import sys
import os
import json
import importlib.util


def load_module_from_path(module_name, file_path, search_path=None):
    """Dynamically load a module from a file path."""
    if search_path and search_path not in sys.path:
        sys.path.insert(0, search_path)
    
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def test_empty_rules_dict(validator_module, library_module):
    """Test: validate_book empty rules have no coverage - empty dict scenario"""
    try:
        validator = validator_module.Validator()
        result = validator.validate({})
        # Should return True for empty rules
        if result != True:
            return {
                "passed": False,
                "error": "Empty rules with empty dict should return True",
                "expected": True,
                "actual": result
            }
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during empty rules dict test: {str(e)}",
            "exception": type(e).__name__
        }


def test_empty_rules_book(validator_module, library_module):
    """Test: validate_book empty rules have no coverage - Book object scenario"""
    try:
        Book = library_module.Book
        validator = validator_module.Validator()
        book = Book("Test Book", "Test Author", 2020, "9781718502703")
        result = validator.validate(book)
        # Should return True for empty rules
        if result != True:
            return {
                "passed": False,
                "error": "Empty rules with Book object should return True",
                "expected": True,
                "actual": result
            }
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during empty rules book test: {str(e)}",
            "exception": type(e).__name__
        }


def test_required_false_return(validator_module, library_module):
    """Test: Required on false return value have no coverage"""
    try:
        Required = validator_module.Required
        validator = validator_module.Validator()
        validator.add({"name": [Required()]})
        
        # Test with None
        result1 = validator.validate({"name": None})
        if result1 != False:
            return {
                "passed": False,
                "error": "Required validator should return False for None value",
                "expected": False,
                "actual": result1
            }
        
        # Test with empty string
        validator2 = validator_module.Validator()
        validator2.add({"name": [Required()]})
        result2 = validator2.validate({"name": ""})
        if result2 != False:
            return {
                "passed": False,
                "error": "Required validator should return False for empty string",
                "expected": False,
                "actual": result2
            }
        
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during Required false test: {str(e)}",
            "exception": type(e).__name__
        }


def test_length_false_return(validator_module, library_module):
    """Test: Length on false return value have no coverage"""
    try:
        Length = validator_module.Length
        validator = validator_module.Validator()
        validator.add({"phone": [Length(min=3, max=13)]})
        
        # Test with string too short
        result = validator.validate({"phone": "+"})
        if result != False:
            return {
                "passed": False,
                "error": "Length validator should return False for string too short",
                "expected": False,
                "actual": result
            }
        
        # Test with string too long
        validator2 = validator_module.Validator()
        validator2.add({"phone": [Length(min=3, max=13)]})
        result2 = validator2.validate({"phone": "12345678901234567890"})
        if result2 != False:
            return {
                "passed": False,
                "error": "Length validator should return False for string too long",
                "expected": False,
                "actual": result2
            }
        
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during Length false test: {str(e)}",
            "exception": type(e).__name__
        }


def test_isbn_false_return(validator_module, library_module):
    """Test: Isbn on false return value have no coverage"""
    try:
        Isbn = validator_module.Isbn
        validator = validator_module.Validator()
        validator.add({"code": [Isbn()]})
        
        # Test with invalid ISBN
        result = validator.validate({"code": "111"})
        if result != False:
            return {
                "passed": False,
                "error": "Isbn validator should return False for invalid ISBN",
                "expected": False,
                "actual": result
            }
        
        # Test with another invalid format
        validator2 = validator_module.Validator()
        validator2.add({"code": [Isbn()]})
        result2 = validator2.validate({"code": "abc123"})
        if result2 != False:
            return {
                "passed": False,
                "error": "Isbn validator should return False for invalid ISBN format",
                "expected": False,
                "actual": result2
            }
        
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during Isbn false test: {str(e)}",
            "exception": type(e).__name__
        }


def test_validate_with_extra_keys(validator_module, library_module):
    """Test: validate method should handle data with keys not in rules"""
    try:
        Required = validator_module.Required
        Phone = validator_module.Phone
        validator = validator_module.Validator()
        validator.add({"phone": [Required(), Phone()]})
        validator.add({"name": [Required()]})
        
        # Data has 'address' key which is not in rules
        data = {
            "name": None,
            "phone": "",
            "address": "test"
        }
        result = validator.validate(data)
        
        # In fixed version, should handle gracefully and return False (due to name and phone errors)
        # In unfixed version, might crash or behave unexpectedly
        if result != False:
            return {
                "passed": False,
                "error": "Validator should handle extra keys and return False due to validation errors",
                "expected": False,
                "actual": result
            }
        
        return {"passed": True}
    except Exception as e:
        return {
            "passed": False,
            "error": f"Exception during extra keys test: {str(e)}",
            "exception": type(e).__name__
        }


def run_tests(test_dir):
    """Run all tests against the specified directory."""
    # Get absolute path
    test_path = os.path.abspath(test_dir)
    
    if not os.path.exists(test_path):
        print(f"Error: Directory '{test_path}' does not exist")
        sys.exit(1)
    
    # Load modules from test directory
    validator_path = os.path.join(test_path, "validator.py")
    library_path = os.path.join(test_path, "library.py")
    
    if not os.path.exists(validator_path):
        print(f"Error: validator.py not found in '{test_path}'")
        sys.exit(1)
    
    if not os.path.exists(library_path):
        print(f"Error: library.py not found in '{test_path}'")
        sys.exit(1)
    
    print(f"Loading modules from: {test_path}")
    
    # Add test path to sys.path for relative imports
    if test_path not in sys.path:
        sys.path.insert(0, test_path)
    
    library_module = load_module_from_path("library", library_path, test_path)
    validator_module = load_module_from_path("validator", validator_path, test_path)
    
    # Run all tests
    tests = [
        ("Empty rules with empty dict", test_empty_rules_dict),
        ("Empty rules with Book object", test_empty_rules_book),
        ("Required validator false return", test_required_false_return),
        ("Length validator false return", test_length_false_return),
        ("Isbn validator false return", test_isbn_false_return),
        ("Handle extra keys in validation", test_validate_with_extra_keys),
    ]
    
    vulnerabilities = []
    test_results = []
    
    for idx, (test_name, test_func) in enumerate(tests, 1):
        print(f"\nRunning test {idx}: {test_name}")
        result = test_func(validator_module, library_module)
        
        test_results.append({
            "id": idx,
            "name": test_name,
            "result": result
        })
        
        if not result.get("passed", False):
            print(f"  ❌ FAILED: {result.get('error', 'Unknown error')}")
            vulnerabilities.append({
                "id": idx,
                "test": test_name,
                "result": result
            })
        else:
            print(f"  ✅ PASSED")
    
    return vulnerabilities, test_results


def generate_report(vulnerabilities, test_results, test_dir):
    """Generate report.json with vulnerability details."""
    
    # Categorize vulnerabilities by severity
    severity_map = {
        1: "high",  # Empty rules dict
        2: "high",  # Empty rules book
        3: "medium",  # Required false
        4: "medium",  # Length false
        5: "medium",  # Isbn false
        6: "high",   # Extra keys handling
    }
    
    summary = {
        "total_vulnerabilities": len(vulnerabilities),
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }
    
    details = []
    
    for vuln in vulnerabilities:
        vuln_id = vuln["id"]
        severity = severity_map.get(vuln_id, "medium")
        summary[severity] += 1
        
        # Map test to file and explanation
        file_location = "validator.py"
        line_numbers = []
        fix_explanation = ""
        original = ""
        updated = ""
        
        if vuln_id == 1 or vuln_id == 2:
            # Empty rules tests
            line_numbers = [27, 28]
            original = "def validate(self, object):\n    if isinstance(object, Book):"
            updated = "def validate(self, object):\n    if len(self.rules) == 0:\n        return True\n    if isinstance(object, Book):"
            fix_explanation = "Add check for empty rules at the beginning of validate() method to return True when no validation rules are defined, ensuring proper handling of edge cases."
        
        elif vuln_id == 3:
            # Required false return
            line_numbers = [79]
            original = 'class Required:\n    def __init__(self, message="Validation error"):'
            updated = 'class Required:\n    def __init__(self, message="Field is required"):'
            fix_explanation = "Update Required validator default message to be more descriptive ('Field is required' instead of 'Validation error') to improve test coverage and error reporting."
        
        elif vuln_id == 4:
            # Length false return
            line_numbers = [88]
            original = 'class Length:\n    def __init__(self, min, max, message="Validation error"):'
            updated = 'class Length:\n    def __init__(self, min, max, message="Wrong length"):'
            fix_explanation = "Update Length validator default message to be more descriptive ('Wrong length' instead of 'Validation error') to enable better testing of false return value scenarios."
        
        elif vuln_id == 5:
            # Isbn false return
            line_numbers = [107]
            original = 'class Isbn(Expression):\n    def __init__(self, message="Validation error"):'
            updated = 'class Isbn(Expression):\n    def __init__(self, message="Wrong ISBN"):'
            fix_explanation = "Update Isbn validator default message to be more descriptive ('Wrong ISBN' instead of 'Validation error') to improve test coverage of false return value scenarios."
        
        elif vuln_id == 6:
            # Extra keys handling
            line_numbers = [40, 41]
            original = "for key in object:\n    self.errors[key] = []"
            updated = "for key in object:\n    if key not in self.rules:\n        return False\n    self.errors[key] = []"
            fix_explanation = "Add validation to check if data keys exist in rules before processing, preventing KeyError and improving robustness when handling data with unexpected keys."
        
        details.append({
            "id": vuln_id,
            "file": file_location,
            "line_numbers": line_numbers,
            "original": original,
            "updated": updated,
            "fix_explanation": fix_explanation
        })
    
    report = {
        "summary": summary,
        "details": details
    }
    
    # Write report to file
    report_path = "report.json"
    with open(report_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    print(f"\n{'='*60}")
    print(f"Report generated: {report_path}")
    print(f"{'='*60}")
    print(f"\nSummary:")
    print(f"  Total vulnerabilities: {summary['total_vulnerabilities']}")
    print(f"  Critical: {summary['critical']}")
    print(f"  High: {summary['high']}")
    print(f"  Medium: {summary['medium']}")
    print(f"  Low: {summary['low']}")
    
    if summary['total_vulnerabilities'] == 0:
        print(f"\n✅ All tests passed! No vulnerabilities detected in '{test_dir}'")
    else:
        print(f"\n⚠️  {summary['total_vulnerabilities']} vulnerabilities detected in '{test_dir}'")
    
    return report


def main():
    """Main entry point."""
    if len(sys.argv) != 2:
        print("Usage: python auto_test.py <test_directory>")
        print("Example: python auto_test.py case_after")
        print("Example: python auto_test.py case_before")
        sys.exit(1)
    
    test_dir = sys.argv[1]
    
    print(f"{'='*60}")
    print(f"Validator Coverage Issue - Automated Testing")
    print(f"{'='*60}")
    print(f"Testing directory: {test_dir}")
    
    vulnerabilities, test_results = run_tests(test_dir)
    generate_report(vulnerabilities, test_results, test_dir)


if __name__ == "__main__":
    main()
