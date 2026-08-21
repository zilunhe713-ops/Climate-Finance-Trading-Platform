import hashlib
import json
import re
import unittest
from pathlib import Path

import app


ROOT = Path(__file__).resolve().parent
PUBLIC_TEXT_PATHS = (
    ROOT / "README.md",
    ROOT / "app.py",
    ROOT / ".env.example",
    ROOT / ".vscode" / "launch.json",
    ROOT / ".vscode" / "settings.json",
    ROOT / "docs" / "api-access.md",
    ROOT / "docs" / "rebranding.md",
    ROOT / "scripts" / "build_eight_issuer_climate_evidence.py",
    ROOT / "scripts" / "build_issuer_sector_master.py",
    ROOT / "scripts" / "ingest_authoritative_data.py",
)


class HandoffReadinessTests(unittest.TestCase):
    def test_runtime_and_supported_docs_are_brand_neutral(self):
        for path in PUBLIC_TEXT_PATHS:
            text = path.read_text(encoding="utf-8").lower()
            self.assertNotIn("jennison", text, path)
            self.assertNotIn("jenison", text, path)
        self.assertEqual(
            app.PLATFORM_NAME,
            "Climate Scenario Valuation Research Platform",
        )
        self.assertIn(f"<title>{app.PLATFORM_NAME}</title>", app.HTML)
        self.assertIn(f"<h1>{app.PLATFORM_NAME}</h1>", app.HTML)

    def test_public_runtime_files_have_no_contributor_machine_identity(self):
        forbidden = (
            "/Users/zilunhe/",
            "C:\\Users\\zilunhe\\",
            "zilunhe713@gmail.com",
        )
        for path in PUBLIC_TEXT_PATHS:
            text = path.read_text(encoding="utf-8")
            for marker in forbidden:
                self.assertNotIn(marker, text, path)

    def test_vscode_configuration_is_workspace_relative(self):
        launch = json.loads((ROOT / ".vscode" / "launch.json").read_text())
        config = launch["configurations"][0]
        self.assertEqual(config["program"], "${workspaceFolder}/app.py")
        self.assertEqual(config["cwd"], "${workspaceFolder}")
        self.assertNotIn("python", config)

    def test_license_and_ai_runtime_disclosure_exist(self):
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertTrue(license_text.startswith("MIT License"))
        self.assertIn("OpenAI Codex", readme)
        self.assertIn("does not call an LLM", readme)

    def test_no_high_risk_literal_secret_patterns_in_public_runtime_files(self):
        patterns = (
            re.compile(r"ghp_[A-Za-z0-9]{20,}"),
            re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
            re.compile(r"sk-[A-Za-z0-9]{20,}"),
            re.compile(r"AKIA[0-9A-Z]{16}"),
            re.compile(r"BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY"),
        )
        for path in PUBLIC_TEXT_PATHS:
            text = path.read_text(encoding="utf-8")
            for pattern in patterns:
                self.assertIsNone(pattern.search(text), path)

    def test_sanitized_release_paths_match_manifest_hashes(self):
        for release_id in (
            "CFP-2026-003-R9-20260801T014000Z",
            "CFP-2026-003-R10-20260801T015000Z",
        ):
            release_dir = ROOT / "data" / "releases" / release_id
            csv_path = release_dir / "processed" / "duk_sec_fcff_bridge_2025.csv"
            manifest = json.loads((release_dir / "manifest.json").read_text())
            text = csv_path.read_text(encoding="utf-8")
            self.assertNotIn("/Users/", text)
            relative = csv_path.relative_to(ROOT).as_posix()
            expected = manifest["duk_pilot"]["processed_sha256"][relative]
            actual = hashlib.sha256(csv_path.read_bytes()).hexdigest()
            self.assertEqual(actual, expected)


if __name__ == "__main__":
    unittest.main()
