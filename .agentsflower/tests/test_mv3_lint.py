"""Unit tests for chrome-extension-mv3 scripts/mv3_lint.py CSP token rules."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

FLOW = Path(__file__).resolve().parents[1]
MV3_LINT_SCRIPT = FLOW / "skills" / "chrome-extension-mv3" / "scripts" / "mv3_lint.py"


class Mv3LintCspTokenTests(unittest.TestCase):
    def _run_linter(self, manifest: dict):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td)
            (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
            res = subprocess.run(
                [sys.executable, str(MV3_LINT_SCRIPT), str(root), "--json"],
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            return res, json.loads(res.stdout)

    def _manifest(self, csp):
        return {
            "manifest_version": 3,
            "name": "CSP Rules Test",
            "version": "1.0.0",
            "content_security_policy": csp,
        }

    def _csp_errors(self, data):
        return [f for f in data["findings"]
                if f["rule"] == "content_security_policy" and f["severity"] == "error"]

    def test_wasm_unsafe_eval_in_extension_pages_is_allowed(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'"}))
        self.assertEqual(res.returncode, 0,
                         f"wasm-unsafe-eval is a permitted MV3 source: {res.stdout}")
        self.assertEqual(data["verdict"], "MV3_COMPLIANT")
        self.assertEqual(self._csp_errors(data), [])

    def test_wasm_unsafe_eval_in_sandbox_is_allowed(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'",
             "sandbox": "script-src 'self' 'wasm-unsafe-eval'"}))
        self.assertEqual(res.returncode, 0,
                         f"sandbox wasm-unsafe-eval must pass: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_unsafe_eval_token_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self' 'unsafe-eval'; object-src 'self'"}))
        self.assertNotEqual(res.returncode, 0, "unsafe-eval token must fail the linter")
        self.assertEqual(data["verdict"], "NON_COMPLIANT")
        self.assertTrue(any("unsafe-eval" in f["message"] for f in self._csp_errors(data)),
                        "report must flag the unsafe-eval token")

    def test_unsafe_inline_token_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self' 'unsafe-inline'; object-src 'self'"}))
        self.assertNotEqual(res.returncode, 0, "unsafe-inline token must fail the linter")
        self.assertTrue(any("unsafe-inline" in f["message"] for f in self._csp_errors(data)),
                        "report must flag the unsafe-inline token")

    def test_remote_sources_on_non_script_directives_are_allowed(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; object-src 'self'; "
                                "connect-src https://api.example.com wss://socket.example.com; "
                                "img-src https:; media-src https:"}))
        self.assertEqual(res.returncode, 0,
                         f"https/wss on non-script directives is not remote code: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_remote_source_in_script_src_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self' https://cdn.example.com; object-src 'self'"}))
        self.assertNotEqual(res.returncode, 0, "remote script-src source must fail the linter")
        self.assertTrue(any("remote" in f["message"].lower() for f in self._csp_errors(data)),
                        "report must flag the remote script source")

    def test_remote_default_src_fallback_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "default-src https://cdn.example.com; object-src 'self'"}))
        self.assertNotEqual(res.returncode, 0,
                            "default-src remote source governs scripts without script-src")
        self.assertTrue(any("remote" in f["message"].lower() for f in self._csp_errors(data)),
                        "report must flag the remote default-src source")

    def test_remote_default_src_overridden_by_script_src_is_allowed(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "default-src https://cdn.example.com; script-src 'self'"}))
        self.assertEqual(res.returncode, 0,
                         f"script-src overrides default-src for scripts: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_banned_token_in_connect_src_does_not_trigger_script_ban(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; connect-src 'unsafe-eval'"}))
        self.assertEqual(res.returncode, 0,
                         f"banned token outside script directives is not a script ban: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_remote_source_in_script_src_elem_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; script-src-elem https://cdn.example.com"}))
        self.assertNotEqual(res.returncode, 0,
                            "remote source in script-src-elem must fail the linter")
        self.assertTrue(any("remote" in f["message"].lower() for f in self._csp_errors(data)),
                        "report must flag the remote script-src-elem source")

    def test_unsafe_eval_in_script_src_attr_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; script-src-attr 'unsafe-eval'"}))
        self.assertNotEqual(res.returncode, 0,
                            "unsafe-eval in script-src-attr must fail the linter")
        self.assertTrue(any("unsafe-eval" in f["message"] for f in self._csp_errors(data)),
                        "report must flag the script-src-attr unsafe-eval token")

    def test_remote_source_in_worker_src_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; worker-src https://w.example.com"}))
        self.assertNotEqual(res.returncode, 0,
                            "remote source in worker-src must fail the linter")
        self.assertTrue(any("remote" in f["message"].lower() for f in self._csp_errors(data)),
                        "report must flag the remote worker-src source")

    def test_unsafe_inline_in_worker_src_is_refused(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; worker-src 'unsafe-inline'"}))
        self.assertNotEqual(res.returncode, 0,
                            "unsafe-inline in worker-src must fail the linter")
        self.assertTrue(any("unsafe-inline" in f["message"] for f in self._csp_errors(data)),
                        "report must flag the worker-src unsafe-inline token")

    def test_specific_script_directives_override_remote_default_src(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "default-src https://cdn.example.com; script-src 'self'; "
                                "script-src-elem 'self'; worker-src 'self'"}))
        self.assertEqual(res.returncode, 0,
                         f"explicit 'self' on script directives overrides remote default-src: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_wasm_unsafe_eval_in_worker_src_is_allowed(self):
        res, data = self._run_linter(self._manifest(
            {"extension_pages": "script-src 'self'; worker-src 'self' 'wasm-unsafe-eval'"}))
        self.assertEqual(res.returncode, 0,
                         f"wasm-unsafe-eval is permitted in any script directive: {res.stdout}")
        self.assertEqual(self._csp_errors(data), [])

    def test_mv2_string_csp_is_still_refused(self):
        res, data = self._run_linter(self._manifest(
            "script-src 'self' 'wasm-unsafe-eval'; object-src 'self'"))
        self.assertNotEqual(res.returncode, 0, "MV2 string-form CSP must still fail")
        self.assertTrue(any("MV2" in f["message"] for f in self._csp_errors(data)),
                        "report must flag the MV2 string form")

    def test_missing_csp_is_still_refused(self):
        manifest = self._manifest(None)
        del manifest["content_security_policy"]
        res, data = self._run_linter(manifest)
        self.assertNotEqual(res.returncode, 0, "missing content_security_policy must fail")
        self.assertTrue(self._csp_errors(data), "report must flag the missing CSP")


if __name__ == "__main__":
    unittest.main()
