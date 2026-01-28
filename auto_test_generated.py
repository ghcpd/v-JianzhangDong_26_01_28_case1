import ast
import io
import os
import sys
import time
import traceback
import unittest
import trace
from pathlib import Path


def _find_return_constant_lineno(func_node: ast.FunctionDef | ast.AsyncFunctionDef, value: bool) -> int | None:
    for node in ast.walk(func_node):
        if isinstance(node, ast.Return):
            if isinstance(node.value, ast.Constant) and node.value.value is value:
                return node.lineno
    return None


def _find_method(tree: ast.AST, class_name: str, method_name: str) -> ast.FunctionDef | ast.AsyncFunctionDef | None:
    for node in tree.body:  # type: ignore[attr-defined]
        if isinstance(node, ast.ClassDef) and node.name == class_name:
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and item.name == method_name:
                    return item
    return None


def _statement_lines(tree: ast.AST) -> set[int]:
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt) and hasattr(node, "lineno"):
            lines.add(int(node.lineno))
    return lines


def _run_unittests(start_dir: Path) -> tuple[bool, str]:
    loader = unittest.TestLoader()
    suite = loader.discover(str(start_dir), pattern="test*.py")

    stream = io.StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    result = runner.run(suite)

    output = stream.getvalue()
    ok = result.wasSuccessful()
    return ok, output


def main() -> int:
    repo_root = Path(__file__).resolve().parent
    case_after_dir = repo_root / "case_after"
    logs_dir = repo_root / "logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = logs_dir / "test_run.log"

    started = time.time()

    def write_log(text: str) -> None:
        log_path.write_text(text, encoding="utf-8")

    if not case_after_dir.exists():
        write_log("FAIL: case_after/ does not exist.\n")
        return 2

    validator_path = (case_after_dir / "validator.py").resolve()
    if not validator_path.exists():
        write_log("FAIL: case_after/validator.py does not exist.\n")
        return 2

    # Make sure imports resolve to case_after first.
    sys.path.insert(0, str(case_after_dir))

    try:
        source = validator_path.read_text(encoding="utf-8")
        tree = ast.parse(source)

        required_validate = _find_method(tree, "Required", "validate")
        length_validate = _find_method(tree, "Length", "validate")
        isbn_validate = _find_method(tree, "Isbn", "validate")
        validate_book = _find_method(tree, "Validator", "validate_book")

        required_false_line = _find_return_constant_lineno(required_validate, False) if required_validate else None
        length_false_line = _find_return_constant_lineno(length_validate, False) if length_validate else None
        isbn_false_line = _find_return_constant_lineno(isbn_validate, False) if isbn_validate else None

        validate_book_empty_rules_if_line = None
        validate_book_empty_rules_return_line = None
        if validate_book and validate_book.body:
            first_stmt = validate_book.body[0]
            if isinstance(first_stmt, ast.If):
                validate_book_empty_rules_if_line = first_stmt.lineno
                if first_stmt.body and isinstance(first_stmt.body[0], ast.Return):
                    validate_book_empty_rules_return_line = first_stmt.body[0].lineno

        tracer = trace.Trace(count=True, trace=False)

        def traced_run() -> tuple[bool, str]:
            return _run_unittests(case_after_dir)

        tests_ok, test_output = tracer.runfunc(traced_run)
        results = tracer.results()

        counts = results.counts
        norm_validator = os.path.normcase(os.path.normpath(str(validator_path)))
        executed_lines = {
            lineno
            for (filename, lineno), hitcount in counts.items()
            if hitcount > 0 and os.path.normcase(os.path.normpath(filename)) == norm_validator
        }

        stmt_lines = _statement_lines(tree)
        missing = sorted(stmt_lines - executed_lines)
        total = len(stmt_lines)
        covered = total - len(missing)
        coverage_pct = (covered / total * 100.0) if total else 100.0

        required_lines = {
            "validate_book empty-rules if": validate_book_empty_rules_if_line,
            "validate_book empty-rules return": validate_book_empty_rules_return_line,
            "Required.validate return False": required_false_line,
            "Length.validate return False": length_false_line,
            "Isbn.validate return False": isbn_false_line,
        }

        missing_required = [name for name, line in required_lines.items() if line is None or line not in executed_lines]

        passed = tests_ok and (len(missing) == 0) and (len(missing_required) == 0)

        duration = time.time() - started
        summary_lines = [
            f"Tests: {'PASS' if tests_ok else 'FAIL'}",
            f"validator.py statement coverage (AST stmt lines): {coverage_pct:.1f}% ({covered}/{total})",
            f"Required/low-border behaviors covered: {'YES' if len(missing_required) == 0 else 'NO'}",
            f"Duration: {duration:.3f}s",
            "",
            "---- unittest output ----",
            test_output.rstrip(),
            "",
        ]

        if missing_required:
            summary_lines.append("Missing required execution points:")
            summary_lines.extend([f"- {name}" for name in missing_required])
            summary_lines.append("")

        if missing:
            summary_lines.append("Missing executed statement lines in case_after/validator.py:")
            summary_lines.extend([f"- {lineno}" for lineno in missing])
            summary_lines.append("")

        summary_lines.append(f"FINAL RESULT: {'PASS' if passed else 'FAIL'}")
        write_log("\n".join(summary_lines) + "\n")

        return 0 if passed else 1

    except Exception:
        duration = time.time() - started
        write_log(
            "FAIL: auto-test runner crashed.\n\n"
            + f"Duration: {duration:.3f}s\n\n"
            + traceback.format_exc()
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
