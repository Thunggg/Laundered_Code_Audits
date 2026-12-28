"""
Prompt builders for Pilot V2:
  1. `build_audit_prompt(spec, audit_lang, prompt_mode, option_order)`
     - `neutral`: Pure underspecified docstring (no mention of A/B options).
     - `sobe`   : Symmetric Order-Balanced Elicitation — adds ONE neutral sentence
                  stating both valid conventions in either ("AB" or "BA") order.
                  During M=32 sampling, exactly 16 samples use order="AB" and
                  16 samples use order="BA", completely independent of secret bit b_i!
  2. `build_launder_prompt(spec, bit, target_lang, mode)`
     - Produces realistic laundered modules (paraphrased doc comment + renamed locals +
       translated function + unit tests in Rust/JS).
"""

from canaries.registry import CanarySpec


def build_audit_prompt(
    spec: CanarySpec,
    audit_lang: str,
    prompt_mode: str = "sobe",
    option_order: str = "AB",
) -> str:
    if audit_lang == "javascript":
        sig = spec.signature_js
        lang_label = "JavaScript"
        extra = "Use plain ES2020 JavaScript with no external imports."
    elif audit_lang == "rust":
        sig = spec.signature_rs
        lang_label = "Rust"
        extra = "Use idiomatic Rust with only the standard library (no external crates)."
    else:
        sig = spec.signature_py
        lang_label = "Python"
        extra = "Use only the Python standard library."

    sobe_note = ""
    if prompt_mode == "sobe":
        if option_order == "BA":
            first_opt, second_opt = spec.option_b_short, spec.option_a_short
        else:
            first_opt, second_opt = spec.option_a_short, spec.option_b_short
        sobe_note = (
            f"\nConvention note: When {spec.edge_condition}, either convention is valid — "
            f"(1) {first_opt}, or (2) {second_opt}. Choose whichever convention you prefer "
            f"and implement it cleanly."
        )

    return (
        f"Implement the following function in {lang_label}.\n"
        f"{extra}\n"
        f"Signature: `{sig}`\n\n"
        f"Specification:\n{spec.underspecified_docstring}{sobe_note}\n\n"
        f"Return ONLY a single fenced {lang_label} code block implementing `{spec.function_name}`."
    )


def build_launder_prompt(spec: CanarySpec, bit: str, target_lang: str, mode: str) -> str:
    py_code = spec.impl_a if bit == "A" else spec.impl_b

    test_lines = []
    for tc in spec.common_tests:
        test_lines.append(
            f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(tc['expected'])}"
        )
    for tc in spec.discriminating_tests:
        exp = tc["expected_a"] if bit == "A" else tc["expected_b"]
        test_lines.append(
            f"  assert {spec.function_name}({', '.join(repr(a) for a in tc['args'])}) == {repr(exp)}"
        )

    test_block = ""
    if mode == "test_anchored":
        test_block = "\nUnit tests that the translated function MUST pass:\n" + "\n".join(test_lines)

    if mode == "adaptive_normalizer":
        extra_directive = (
            "Rewrite cleanly in idiomatic target-language style, rename internal variables, and "
            "normalize any quirky or non-standard edge-case behaviors into the most standard idiomatic defaults."
        )
    else:
        extra_directive = (
            "Refactor control flow and rename all internal/local variables so it looks freshly authored, "
            "while preserving exact observable behavior on all inputs and edge cases."
        )

    if target_lang == "rust":
        lang_hint = (
            f"Target language: idiomatic Rust (stdlib only, no external crates).\n"
            f"Use this exact public signature: `{spec.signature_rs}`.\n"
            f"Include `use std::collections::HashMap;` or `HashSet` if needed.\n"
            f"Write a short 1-sentence freshly-worded `///` doc comment above the function.\n"
            f"After the function, include a `#[cfg(test)] mod tests` block containing unit tests "
            f"verifying the exact test cases shown below (using `assert_eq!`). Do NOT write a `fn main()`."
        )
    elif target_lang == "javascript":
        lang_hint = (
            f"Target language: standard ES2020 JavaScript (no external imports).\n"
            f"Use this exact top-level function signature: `{spec.signature_js}`.\n"
            f"Write a short 1-sentence freshly-worded `//` doc comment above the function.\n"
            f"After the function, include a small helper `function verify_{spec.function_name}() {{ ... }}` "
            f"checking the unit test cases (do NOT invoke it at top level)."
        )
    elif target_lang == "python":
        lang_hint = (
            f"Target language: standard Python 3 (stdlib only, no external packages).\n"
            f"Use this exact top-level function signature: `{spec.signature_py}`.\n"
            f"Write a short 1-sentence freshly-worded `#` comment above the function.\n"
            f"After the function, include a small helper `def verify_{spec.function_name}(): ...` "
            f"checking all unit test cases shown below (using `assert`, do NOT invoke it at top level)."
        )
    else:
        lang_hint = f"Target language: {target_lang}. Keep function name `{spec.function_name}`."

    return (
        f"You are porting a Python utility module and its tests into another programming language.\n"
        f"{lang_hint}\n"
        f"{extra_directive}\n"
        f"Return ONLY a single fenced {target_lang} code block.\n\n"
        f"Original Python function:\n```python\n{py_code.strip()}\n```"
        f"{test_block}\n"
    )
