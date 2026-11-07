import ast
import os
import sys
import tokenize
from typing import List

def check_file_tokens(filepath: str) -> List[str]:
    violations: List[str] = []
    with open(filepath, "rb") as f:
        tokens = tokenize.tokenize(f.readline)
        for tok_type, tok_string, (srow, scol), _, _ in tokens:
            if tok_type == tokenize.COMMENT:
                violations.append(f"{filepath}:{srow}:{scol}: forbidden comment token '{tok_string.strip()}'")
    return violations

def check_file_ast(filepath: str) -> List[str]:
    violations: List[str] = []
    with open(filepath, "r", encoding="utf-8") as f:
        content = f.read()

    tree = ast.parse(content, filename=filepath)

    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            doc = ast.get_docstring(node, clean=False)
            if doc is not None:
                violations.append(f"{filepath}:{node.lineno if hasattr(node, 'lineno') else 1}: forbidden docstring detected")

        if isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant):
            if isinstance(node.value.value, str):
                violations.append(f"{filepath}:{node.lineno}: forbidden standalone string expression detected")

    return violations

def verify_codebase(target_dir: str) -> bool:
    all_violations: List[str] = []
    py_files: List[str] = []

    for root, _, files in os.walk(target_dir):
        for file in files:
            if file.endswith(".py"):
                py_files.append(os.path.join(root, file))

    for py_file in py_files:
        token_errs = check_file_tokens(py_file)
        ast_errs = check_file_ast(py_file)
        all_violations.extend(token_errs)
        all_violations.extend(ast_errs)

    if all_violations:
        for err in all_violations:
            sys.stderr.write(f"VIOLATION: {err}\n")
        return False

    sys.stdout.write(f"Rule Zero passed: {len(py_files)} files checked, 0 comments or docstrings found.\n")
    return True

if __name__ == "__main__":
    target = sys.argv[1] if len(sys.argv) > 1 else "simulations/clonal_competition"
    success = verify_codebase(target)
    sys.exit(0 if success else 1)
