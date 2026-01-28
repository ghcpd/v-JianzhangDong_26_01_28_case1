import os
import sys
import traceback


WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
CASE_AFTER_DIR = os.path.join(WORKSPACE_DIR, "case_after")

if CASE_AFTER_DIR not in sys.path:
    sys.path.insert(0, CASE_AFTER_DIR)


def _run_checks():
    from validator import Validator, Required, Length, Isbn
    from library import Book

    results = []

    validator = Validator()
    book = Book("Clean Code", "Robert C. Martin", 2008, "9780132350884")
    results.append(("validate_book_empty_rules", validator.validate_book(book) is True))

    required = Required(message="Field is required")
    length = Length(min=2, max=4, message="Wrong Length")
    isbn = Isbn(message="Wrong Isbn")

    results.append(("required_false_empty", required.validate("") is False))
    results.append(("length_false_short", length.validate("a") is False))
    results.append(("length_false_long", length.validate("abcde") is False))
    results.append(("isbn_false_invalid", isbn.validate("not-an-isbn") is False))

    return results


def main():
    logs_dir = os.path.join(WORKSPACE_DIR, "logs")
    os.makedirs(logs_dir, exist_ok=True)
    log_path = os.path.join(logs_dir, "test_run.log")

    status = "PASS"
    summary_lines = []
    try:
        results = _run_checks()
        failed = [name for name, ok in results if not ok]
        if failed:
            status = "FAIL"
            summary_lines.append("Failed checks: " + ", ".join(failed))
        else:
            summary_lines.append("All checks passed.")
    except Exception:
        status = "FAIL"
        summary_lines.append("Exception during checks:")
        summary_lines.append(traceback.format_exc().strip())

    with open(log_path, "w", encoding="utf-8") as log_file:
        log_file.write(f"Status: {status}\n")
        for line in summary_lines:
            log_file.write(line + "\n")

    print(f"{status}: " + " | ".join(summary_lines))


if __name__ == "__main__":
    main()
