"""현재 소스에 적용되는 AST 기반 프로젝트 제약 시험."""

import ast
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
ALLOWED_IMPORTS = {
    "__future__", "collections", "collections.abc", "typing", "dataclasses",
    "datetime", "hashlib", "shlex", "sys", "enum",
}
FORBIDDEN_SORT_MODULES = {"heapq", "bisect"}
FORBIDDEN_GRAPH_MODULES = {"graphlib", "networkx", "igraph"}

# 주요 3.11 이상 전용 모듈·내장 이름·표준 라이브러리 이름을 검출한다.
NEW_MODULES = {"tomllib", "annotationlib", "compression", "concurrent.interpreters"}
NEW_BUILTINS = {"ExceptionGroup", "BaseExceptionGroup"}
NEW_MEMBERS = {
    "typing": {
        "Self", "LiteralString", "Never", "Required", "NotRequired",
        "TypeVarTuple", "Unpack", "assert_type", "assert_never", "reveal_type",
        "dataclass_transform", "override", "TypeAliasType", "ReadOnly", "TypeIs",
        "NoDefault", "get_protocol_members", "is_protocol", "evaluate_forward_ref",
    },
    "datetime": {"UTC"},
    "enum": {
        "StrEnum", "ReprEnum", "FlagBoundary", "EnumCheck", "verify",
        "member", "nonmember", "global_enum", "show_flag_values",
    },
    "hashlib": {"file_digest"},
    "itertools": {"batched"},
    "math": {"cbrt", "exp2", "sumprod", "fma"},
    "asyncio": {"TaskGroup", "Runner", "timeout", "timeout_at"},
    "ast": {"TryStar", "TypeAlias", "TypeVar", "TypeVarTuple", "ParamSpec"},
}


def _source_paths():
    """루트 엔트리 포인트와 현재 패키지·시험 소스 파일을 찾는다."""
    yield from ROOT.glob("*.py")
    yield from (ROOT / "minigit").rglob("*.py")
    yield from (ROOT / "tests").rglob("*.py")


def _trees():
    for path in _source_paths():
        yield path.relative_to(ROOT), ast.parse(path.read_text(encoding="utf-8"))


def _absolute_modules(node):
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
        return [node.module]
    return []


def _is_minigit(module):
    return module == "minigit" or module.startswith("minigit.")


class TestConstraints(unittest.TestCase):
    def test_no_sorting_api(self):
        """T-CON-01: 전체 구현과 시험에서 정렬 API 사용을 금지한다."""
        for path, tree in _trees():
            for node in ast.walk(tree):
                for module in _absolute_modules(node):
                    self.assertNotIn(module.split(".")[0], FORBIDDEN_SORT_MODULES, str(path))
                if isinstance(node, ast.Name):
                    self.assertNotEqual(node.id, "sorted", f"{path}:{node.lineno}")
                elif isinstance(node, ast.Attribute):
                    self.assertNotIn(node.attr, {"sort", "sorted"}, f"{path}:{node.lineno}")

    def test_import_allowlist(self):
        """T-CON-02: 그래프 라이브러리 금지 및 minigit import 허용 목록."""
        for path, tree in _trees():
            for node in ast.walk(tree):
                for module in _absolute_modules(node):
                    detail = f"{path}:{node.lineno}: {module}"
                    self.assertNotIn(module.split(".")[0], FORBIDDEN_GRAPH_MODULES, detail)
                    if path.parts[0] == "minigit":
                        self.assertTrue(module in ALLOWED_IMPORTS or _is_minigit(module), detail)

    def test_independent_algorithms(self):
        """T-CON-03: 알고리즘 모듈의 절대·상대 패키지 내부 import를 금지한다."""
        for path, tree in _trees():
            if path.parts[:2] != ("minigit", "algorithms"):
                continue
            for node in ast.walk(tree):
                for module in _absolute_modules(node):
                    self.assertFalse(_is_minigit(module), f"{path}:{node.lineno}")
                if isinstance(node, ast.ImportFrom):
                    self.assertEqual(node.level, 0, f"{path}:{node.lineno}")

    def test_python310_static_compatibility(self):
        """T-CON-04: 3.10 문법·전용 이름 정적 검사이며 실제 3.10 실행은 아니다."""
        for path in _source_paths():
            relative = path.relative_to(ROOT)
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(relative), feature_version=(3, 10))
            module_aliases = {}
            for node in ast.walk(tree):
                for module in _absolute_modules(node):
                    for new_module in NEW_MODULES:
                        self.assertFalse(
                            module == new_module or module.startswith(new_module + "."),
                            f"{relative}:{node.lineno}: {module}",
                        )
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        module_aliases[alias.asname or alias.name.split(".")[0]] = alias.name
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    for alias in node.names:
                        self.assertNotIn(alias.name, NEW_MEMBERS.get(node.module, set()),
                                         f"{relative}:{node.lineno}: {alias.name}")

            for node in ast.walk(tree):
                detail = f"{relative}:{getattr(node, 'lineno', 1)}"
                # 3.10의 ast에는 TryStar나 TypeAlias 클래스가 없을 수 있다.
                self.assertNotIn(type(node).__name__, {"TryStar", "TypeAlias"}, detail)
                self.assertFalse(getattr(node, "type_params", ()), detail)
                if isinstance(node, ast.Name):
                    self.assertNotIn(node.id, NEW_BUILTINS, detail)
                elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name):
                    module = module_aliases.get(node.value.id)
                    self.assertNotIn(node.attr, NEW_MEMBERS.get(module, set()), detail)

    def test_public_docstrings(self):
        """T-CON-05: minigit 모듈 및 공개 함수·클래스의 docstring 존재 여부."""
        for path, tree in _trees():
            if path.parts[0] != "minigit":
                continue
            self.assertTrue(ast.get_docstring(tree), str(path))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    if not node.name.startswith("_"):
                        self.assertTrue(ast.get_docstring(node), f"{path}:{node.lineno}: {node.name}")
