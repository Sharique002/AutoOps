"""Unit tests for repository secret hygiene and documentation alignment."""
from pathlib import Path
import re

REPO_ROOT = Path(__file__).resolve().parent.parent

PLACEHOLDER_PASSWORDS = {
    "ChangeMeToAStrongPassword123!",
}


def test_env_examples_exist_and_use_placeholders():
    """Verify .env templates define required keys without real credentials."""
    templates = [
        REPO_ROOT / ".env.example",
        REPO_ROOT / "nagios" / ".env.example",
    ]
    for tpl_path in templates:
        assert tpl_path.is_file(), f"Missing template file: {tpl_path}"
        content = tpl_path.read_text(encoding="utf-8")
        assert "NAGIOSADMIN_USER=" in content
        assert "NAGIOSADMIN_PASS=" in content

        for line in content.splitlines():
            stripped = line.strip()
            if stripped.startswith("NAGIOSADMIN_PASS="):
                value = stripped.split("=", 1)[1].strip()
                assert value in PLACEHOLDER_PASSWORDS, (
                    f"Non-placeholder value in {tpl_path}"
                )


def test_docs_mirror_assets_are_synchronized():
    """Verify public documentation mirrors match canonical source docs."""
    doc_pairs = [
        ("README.md", "web/public/docs/README.md"),
        ("HOW_TO_USE.md", "web/public/docs/HOW_TO_USE.md"),
        (
            "docs/report/AutoOps_Final_Project_Report.md",
            "web/public/docs/report/AutoOps_Final_Project_Report.md",
        ),
        (
            "docs/report/architecture.md",
            "web/public/docs/report/architecture.md",
        ),
        (
            "docs/report/security_and_risk_assessment.md",
            "web/public/docs/report/security_and_risk_assessment.md",
        ),
        (
            "docs/report/testing_and_evaluation.md",
            "web/public/docs/report/testing_and_evaluation.md",
        ),
        (
            "docs/report/final_acceptance_matrix.md",
            "web/public/docs/report/final_acceptance_matrix.md",
        ),
        (
            "docs/report/website-fix-baseline.md",
            "web/public/docs/report/website-fix-baseline.md",
        ),
        (
            "docs/report/website-implementation.md",
            "web/public/docs/report/website-implementation.md",
        ),
    ]
    for src_rel, web_rel in doc_pairs:
        src_text = (REPO_ROOT / src_rel).read_text(encoding="utf-8")
        web_text = (REPO_ROOT / web_rel).read_text(encoding="utf-8")
        assert len(src_text) > 0, f"Empty documentation file: {src_rel}"
        assert src_text == web_text, (
            f"Documentation mirror out of sync: {src_rel} != {web_rel}"
        )


def test_user_manuals_contain_no_literal_passwords():
    """Ensure user-facing docs and README contain no hardcoded secrets."""
    doc_files = [
        REPO_ROOT / "README.md",
        REPO_ROOT / "HOW_TO_USE.md",
        REPO_ROOT / "web" / "README.md",
        REPO_ROOT / "web" / "public" / "docs" / "README.md",
        REPO_ROOT / "web" / "public" / "docs" / "HOW_TO_USE.md",
    ]
    forbidden_patterns = [
        r"AutoOpsPass",
        r"AutoOps_Rotated",
        r"gh[pousr]_[0-9A-Za-z]{20,}",
        r"github_pat_[0-9A-Za-z_]{20,}",
        r"BEGIN\s+[A-Z0-9\s]*PRIVATE KEY",
    ]
    for path in doc_files:
        content = path.read_text(encoding="utf-8")
        for pat in forbidden_patterns:
            assert not re.search(pat, content, re.IGNORECASE), (
                f"Suspicious pattern detected in {path.name}"
            )
