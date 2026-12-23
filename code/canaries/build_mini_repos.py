"""
Builds realistic Test-Anchored Mini-Libraries from the 20 pilot canaries.

Why Test-Anchored Mini-Libraries?
- Instead of 20 isolated functions, functions are grouped into 4 domain packages
  (`fin_alloc`, `time_ops`, `text_sched`, `core_compat`).
- Each package contains:
    1) `module.py`      - clean implementations using the owner's secret bit b_i in {A, B}
    2) `usage.py`       - realistic call-site wrappers
    3) `test_module.py` - unit tests anchoring BOTH common behavior AND the chosen convention b_i
- Secret bits are saved to `secret_bits.json` (kept private by the owner, NEVER released
  inside the repository).
"""

import json
import os
import random
import sys
from typing import Dict, List

CODE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO_ROOT = os.path.dirname(CODE_ROOT)
if CODE_ROOT not in sys.path:
    sys.path.insert(0, CODE_ROOT)

from canaries.registry import CANARIES, CanarySpec


def generate_secret_bits(seed: int = 2027) -> Dict[str, str]:
    rng = random.Random(seed)
    return {c.canary_id: rng.choice(["A", "B"]) for c in CANARIES}


def build_mini_repos(output_dir: str, seed: int = 2027) -> Dict[str, str]:
    os.makedirs(output_dir, exist_ok=True)
    secret_bits = generate_secret_bits(seed=seed)

    secret_path = os.path.join(output_dir, "secret_bits.json")
    with open(secret_path, "w", encoding="utf-8", newline="\n") as f:
        json.dump({"seed": seed, "bits": secret_bits}, f, indent=2)

    by_pkg: Dict[str, List[CanarySpec]] = {}
    for c in CANARIES:
        by_pkg.setdefault(c.domain_pkg, []).append(c)

    repos_root = os.path.join(output_dir, "repos")
    os.makedirs(repos_root, exist_ok=True)

    manifest = []
    for pkg, specs in by_pkg.items():
        pkg_dir = os.path.join(repos_root, pkg)
        os.makedirs(pkg_dir, exist_ok=True)

        # 1. module.py
        mod_lines = [f'"""Utility module for {pkg}."""\n\n']
        for c in specs:
            bit = secret_bits[c.canary_id]
            impl = c.impl_a if bit == "A" else c.impl_b
            lines = impl.strip().splitlines()
            def_line = lines[0]
            body = lines[1:]
            doc_escaped = c.underspecified_docstring.replace('"""', '\\"\\"\\"')
            mod_lines.append(f"{def_line}\n")
            mod_lines.append(f'    """{doc_escaped}"""\n')
            for bl in body:
                mod_lines.append(f"{bl}\n")
            mod_lines.append("\n\n")

        with open(os.path.join(pkg_dir, "module.py"), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(mod_lines)

        # 2. usage.py
        fn_names = ", ".join(c.function_name for c in specs)
        usage_lines = [
            f'"""High-level workflows calling {pkg}.module."""\n\n',
            f"from module import {fn_names}\n\n",
        ]
        for c in specs:
            usage_lines.append(c.usage_snippet.strip() + "\n\n\n")
        with open(os.path.join(pkg_dir, "usage.py"), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(usage_lines)

        # 3. test_module.py
        test_lines = [
            f'"""Unit tests for {pkg}.module."""\n\n',
            "import unittest\n",
            f"from module import {fn_names}\n\n\n",
            f"class Test{pkg.title().replace('_', '')}(unittest.TestCase):\n",
        ]
        for c in specs:
            bit = secret_bits[c.canary_id]
            test_lines.append(f"    def test_{c.function_name}(self):\n")
            for tc in c.common_tests:
                args_repr = ", ".join(repr(a) for a in tc["args"])
                test_lines.append(
                    f"        self.assertEqual({c.function_name}({args_repr}), {repr(tc['expected'])})\n"
                )
            for tc in c.discriminating_tests:
                args_repr = ", ".join(repr(a) for a in tc["args"])
                exp = tc["expected_a"] if bit == "A" else tc["expected_b"]
                test_lines.append(
                    f"        self.assertEqual({c.function_name}({args_repr}), {repr(exp)})\n"
                )
            test_lines.append("\n")

        test_lines.append('if __name__ == "__main__":\n    unittest.main()\n')
        with open(os.path.join(pkg_dir, "test_module.py"), "w", encoding="utf-8", newline="\n") as f:
            f.writelines(test_lines)

        manifest.append({
            "package": pkg,
            "path": f"repos/{pkg}",
            "canaries": [c.canary_id for c in specs],
        })

    with open(os.path.join(output_dir, "manifest.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(manifest, f, indent=2)

    return secret_bits


if __name__ == "__main__":
    default_out = os.path.join(REPO_ROOT, "results", "pilot", "mini_repos")
    build_mini_repos(default_out, seed=2027)
    print(f"Built 4 test-anchored mini-repositories in {default_out}")
