"""Code analysis tools — AST parsing, complexity analysis, function discovery."""

import ast
from pathlib import Path


def analyze_complexity(path: str) -> str:
    """Analyze cyclomatic complexity of functions in a Python file.

    Args:
        path: Path to the Python file.
    """
    filepath = Path(path)
    if not filepath.exists():
        return f"Error: file not found: {path}"

    try:
        source = filepath.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except SyntaxError as e:
        return f"Syntax error in {path}: {e}"
    except Exception as e:
        return f"Error parsing file: {e}"

    results = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            complexity = _cyclomatic_complexity(node)
            loc = node.end_lineno - node.lineno + 1 if node.end_lineno else 0
            label = "HIGH" if complexity > 10 else ("MEDIUM" if complexity > 5 else "LOW")
            results.append(
                f"  {node.name}() @ line {node.lineno}: "
                f"complexity={complexity} ({label}), lines={loc}"
            )

    if not results:
        return f"No functions found in {path}"

    return f"Complexity analysis for {path}:\n" + "\n".join(results)


def find_functions(path: str) -> str:
    """List all functions and classes in a Python file with their signatures.

    Args:
        path: Path to the Python file.
    """
    filepath = Path(path)
    if not filepath.exists():
        return f"Error: file not found: {path}"

    try:
        source = filepath.read_text(encoding="utf-8")
        tree = ast.parse(source)
    except SyntaxError as e:
        return f"Syntax error in {path}: {e}"
    except Exception as e:
        return f"Error parsing file: {e}"

    results = []
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, ast.ClassDef):
            bases = [ast.unparse(b) for b in node.bases] if node.bases else []
            bases_str = f"({', '.join(bases)})" if bases else ""
            results.append(f"  class {node.name}{bases_str} @ line {node.lineno}")
            for child in node.body:
                if isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    sig = _get_signature(child)
                    results.append(f"    def {child.name}({sig}) @ line {child.lineno}")
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            sig = _get_signature(node)
            results.append(f"  def {node.name}({sig}) @ line {node.lineno}")

    if not results:
        return f"No functions or classes found in {path}"

    return f"Structure of {path}:\n" + "\n".join(results)


def check_style(path: str) -> str:
    """Check Python code style issues (basic checks without external tools).

    Args:
        path: Path to the Python file.
    """
    filepath = Path(path)
    if not filepath.exists():
        return f"Error: file not found: {path}"

    try:
        lines = filepath.read_text(encoding="utf-8").split("\n")
    except Exception as e:
        return f"Error reading file: {e}"

    issues = []
    for i, line in enumerate(lines, 1):
        if len(line.rstrip()) > 100:
            issues.append(f"  Line {i}: too long ({len(line.rstrip())} > 100 chars)")
        if line.rstrip().endswith(" "):
            issues.append(f"  Line {i}: trailing whitespace")
        if "\t" in line:
            issues.append(f"  Line {i}: tab character found")

    if not issues:
        return f"No style issues found in {path}"

    return f"Style issues in {path}:\n" + "\n".join(issues[:30])


def _cyclomatic_complexity(node: ast.FunctionDef | ast.AsyncFunctionDef) -> int:
    complexity = 1
    for child in ast.walk(node):
        if isinstance(child, (ast.If, ast.While, ast.For, ast.AsyncFor,
                              ast.ExceptHandler, ast.With, ast.AsyncWith,
                              ast.And, ast.Or)):
            complexity += 1
        elif isinstance(child, ast.BoolOp):
            complexity += len(child.values) - 1
        elif isinstance(child, ast.Match):
            complexity += 1
    return complexity


def _get_signature(node: ast.FunctionDef | ast.AsyncFunctionDef) -> str:
    args = []
    for arg in node.args.args:
        annotation = f": {ast.unparse(arg.annotation)}" if arg.annotation else ""
        args.append(arg.arg + annotation)
    if node.returns:
        return f"{', '.join(args)}) -> {ast.unparse(node.returns)}"
    return ", ".join(args)
