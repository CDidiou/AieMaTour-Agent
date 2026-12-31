"""Read-only structural analysis. Target code is parsed, never imported or executed."""

import ast
from datetime import UTC, datetime
from pathlib import Path

MAX_BYTES = 1024 * 1024
IGNORED = {".git", ".venv", "venv", "__pycache__", "node_modules", "dist", "build"}


def _module_name(relative: str) -> str:
    parts = list(Path(relative).with_suffix("").parts)
    if parts and parts[0] == "src":
        parts.pop(0)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def analyze_repository(repository: str | Path) -> dict:
    root = Path(repository).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"Repository path is not a directory: {root}")

    py_sources, md_sources, skipped = [], [], []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        rel = path.relative_to(root)
        if any(part in IGNORED for part in rel.parts):
            continue
        if path.name.startswith(".env") or path.name in {"id_rsa", "id_ed25519"}:
            continue
        if path.suffix.lower() not in {".py", ".md"}:
            continue
        try:
            if path.stat().st_size > MAX_BYTES:
                skipped.append({"file": rel.as_posix(), "reason": "over_1_mib"})
                continue
            content = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as exc:
            skipped.append({"file": rel.as_posix(), "reason": type(exc).__name__})
            continue
        target = py_sources if path.suffix.lower() == ".py" else md_sources
        target.append((rel.as_posix(), content))

    module_names = {_module_name(name) for name, _ in py_sources}
    modules, errors, unresolved, headings = [], [], [], []
    classes = functions = import_count = 0

    for filename, source in py_sources:
        module = _module_name(filename)
        try:
            tree = ast.parse(source, filename=filename)
        except SyntaxError as exc:
            errors.append({"file": filename, "line": exc.lineno, "message": exc.msg})
            continue
        imports, class_names, function_names = [], [], []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.extend(alias.name for alias in node.names)
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    parts = module.split(".")[:-1]
                    if node.level > 1:
                        parts = parts[:max(0, len(parts) - node.level + 1)]
                    base = ".".join(parts + ([node.module] if node.module else []))
                else:
                    base = node.module or ""
                imports.append(base)
            elif isinstance(node, ast.ClassDef):
                class_names.append(node.name)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                function_names.append(node.name)
        for imported in imports:
            internal = imported in module_names or any(
                name.startswith(imported + ".") or imported.startswith(name + ".")
                for name in module_names
            )
            if imported and not internal and imported != "__future__":
                unresolved.append({"file": filename, "module": imported})
        classes += len(class_names)
        functions += len(function_names)
        import_count += len(imports)
        modules.append({
            "file": filename, "module": module, "imports": sorted(set(imports)),
            "classes": sorted(class_names), "functions": sorted(function_names),
        })

    for filename, source in md_sources:
        for line_no, line in enumerate(source.splitlines(), 1):
            stripped = line.lstrip()
            count = len(stripped) - len(stripped.lstrip("#"))
            title = stripped[count:].strip()
            if 1 <= count <= 6 and title:
                headings.append({"file": filename, "line": line_no, "level": count, "title": title})

    return {
        "analyzed_at": datetime.now(UTC).isoformat(),
        "repository_path": str(root),
        "summary": {
            "python_files": len(py_sources), "modules": len(modules), "classes": classes,
            "functions": functions, "imports": import_count, "markdown_files": len(md_sources),
            "markdown_headings": len(headings),
        },
        "modules": modules, "markdown_headings": headings,
        "unresolved_imports": unresolved, "parse_errors": errors, "skipped_files": skipped,
    }
