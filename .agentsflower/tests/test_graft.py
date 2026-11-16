"""Unit and integration tests for AgentsFlower Graft integration."""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

FLOW = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(FLOW / "tools"))
import graft
import mcp_server


class GraftResolverTests(unittest.TestCase):
    def test_resolve_graft_finds_in_path(self):
        with patch("shutil.which") as mock_which:
            mock_which.side_effect = lambda cmd: "/usr/local/bin/graft" if cmd == "graft" else None
            exe, err = graft.resolve_graft(auto_install=False)
            self.assertEqual(exe, "/usr/local/bin/graft")
            self.assertIsNone(err)

    def test_resolve_graft_auto_install_fails_when_npm_missing(self):
        with patch("shutil.which", return_value=None), patch.dict(os.environ, {"APPDATA": ""}):
            exe, err = graft.resolve_graft(auto_install=True)
            self.assertIsNone(exe)
            self.assertIn("npm is not found", err)

    def test_runtime_graph_dir_is_outside_worktree(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "fake_repo"
            repo.mkdir()
            rdir = graft.runtime_graph_dir(repo, flow_root=FLOW)
            self.assertTrue(rdir.is_dir())
            self.assertIn(".runtime", str(rdir))
            self.assertIn("graft", str(rdir))


class GraftCommandTests(unittest.TestCase):
    @patch("graft.run_graft_cmd")
    def test_graft_build(self, mock_cmd):
        mock_cmd.return_value = (0, "Built 12 files")
        res = graft.graft_build(Path("."))
        self.assertTrue(res["ok"])
        self.assertEqual(res["exit_code"], 0)
        self.assertIn("Built", res["output"])

    @patch("graft.run_graft_cmd")
    def test_graft_query(self, mock_cmd):
        mock_cmd.return_value = (0, "match: src/app.py:42")
        res = graft.graft_query(Path("."), "where is app?")
        self.assertTrue(res["ok"])
        self.assertEqual(res["question"], "where is app?")

    @patch("graft.run_graft_cmd")
    def test_graft_symbols(self, mock_cmd):
        mock_cmd.return_value = (0, "def foo(): ...")
        res = graft.graft_symbols(Path("."), "src/app.py")
        self.assertTrue(res["ok"])
        self.assertEqual(res["file"], "src/app.py")

    @patch("graft.run_graft_cmd")
    def test_graft_impact_symbol(self, mock_cmd):
        mock_cmd.return_value = (0, json.dumps({
            "matches": [
                {"symbol": {"path": "src/app.py"}, "hits": [{"path": "src/caller.py"}]}
            ]
        }))
        res = graft.graft_impact(Path("."), "my_func")
        self.assertTrue(res["ok"])
        self.assertIsNotNone(res["data"])
        self.assertEqual(
            mock_cmd.call_args[0][1],
            ["callers", "my_func", "--depth", "all", "--json"],
        )

    @patch("graft.run_graft_cmd")
    def test_graft_impact_file_target_carries_target_in_argv(self, mock_cmd):
        mock_cmd.return_value = (0, json.dumps({"query": "src/app.py", "matches": []}))
        res = graft.graft_impact(Path("."), "src/app.py")
        self.assertTrue(res["ok"])
        self.assertEqual(
            mock_cmd.call_args[0][1],
            ["callers", "src/app.py", "--depth", "all", "--json"],
        )

    @patch("graft.run_graft_cmd")
    def test_graft_impact_distinct_file_targets_distinct_calls(self, mock_cmd):
        mock_cmd.side_effect = [
            (0, json.dumps({"query": "src/a.py", "matches": [{"symbol": {"path": "src/a.py"}, "hits": [{"path": "src/b.py"}]}]})),
            (0, json.dumps({"query": "src/b.py", "matches": [{"symbol": {"path": "src/b.py"}, "hits": [{"path": "src/c.py"}]}]})),
        ]
        res_a = graft.graft_impact(Path("."), "src/a.py")
        res_b = graft.graft_impact(Path("."), "src/b.py")
        self.assertEqual(mock_cmd.call_count, 2)
        self.assertEqual(
            mock_cmd.call_args_list[0][0][1],
            ["callers", "src/a.py", "--depth", "all", "--json"],
        )
        self.assertEqual(
            mock_cmd.call_args_list[1][0][1],
            ["callers", "src/b.py", "--depth", "all", "--json"],
        )
        self.assertIn("src/a.py", res_a["raw"])
        self.assertIn("src/b.py", res_b["raw"])
        self.assertNotEqual(res_a["data"], res_b["data"])

    @patch("graft.run_graft_cmd")
    def test_graft_impact_error_shape(self, mock_cmd):
        mock_cmd.return_value = (1, "x no symbol src/missing.py")
        res = graft.graft_impact(Path("."), "src/missing.py")
        self.assertFalse(res["ok"])
        self.assertEqual(res["exit_code"], 1)
        self.assertIsNone(res["data"])
        self.assertEqual(res["raw"], "x no symbol src/missing.py")
        self.assertEqual(res["target"], "src/missing.py")

    @patch("graft.graft_impact")
    def test_graft_blast_radius_extracts_paths(self, mock_impact):
        mock_impact.return_value = {
            "ok": True,
            "data": {
                "matches": [
                    {"symbol": {"path": "src/a.py"}, "hits": [{"path": "src/b.py"}]}
                ],
                "affected_files": ["src/c.py"]
            }
        }
        files = graft.graft_blast_radius(Path("."), ["my_symbol"])
        self.assertEqual(files, ["src/a.py", "src/b.py", "src/c.py"])


class GraftStatusTests(unittest.TestCase):
    """T-260 (F12c): a missing/failing graft graph is never reported as a
    genuinely empty analysis - nonzero and unavailable cases stay distinct."""

    @patch("graft.run_graft_cmd")
    def test_impact_empty_is_healthy_empty(self, mock_cmd):
        mock_cmd.return_value = (0, json.dumps({"query": "sym", "matches": []}))
        res = graft.graft_impact(Path("."), "sym")
        self.assertTrue(res["ok"])
        self.assertEqual(res["status"], "empty")
        self.assertIsNone(res["error"])

    @patch("graft.run_graft_cmd")
    def test_impact_nonzero_is_error_not_empty(self, mock_cmd):
        mock_cmd.return_value = (1, "x no symbol sym")
        res = graft.graft_impact(Path("."), "sym")
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "error")
        self.assertEqual(res["error"], "x no symbol sym")

    @patch("graft.run_graft_cmd")
    def test_impact_missing_binary_is_unavailable(self, mock_cmd):
        mock_cmd.return_value = (1, "[graft error] graft executable not found (auto-install disabled)")
        res = graft.graft_impact(Path("."), "sym")
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "unavailable")
        self.assertIn("not found", res["error"])

    @patch("graft.run_graft_cmd")
    def test_impact_non_json_output_is_error(self, mock_cmd):
        mock_cmd.return_value = (0, "garbage not json")
        res = graft.graft_impact(Path("."), "sym")
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "error")
        self.assertIsNone(res["data"])

    @patch("graft.run_graft_cmd")
    def test_query_and_symbols_status(self, mock_cmd):
        mock_cmd.return_value = (1, "[graft error] missing")
        res = graft.graft_query(Path("."), "q")
        self.assertFalse(res["ok"])
        self.assertEqual(res["status"], "unavailable")
        self.assertIn("missing", res["error"])
        res = graft.graft_symbols(Path("."), "f.py")
        self.assertEqual(res["status"], "unavailable")
        mock_cmd.return_value = (0, "results")
        self.assertEqual(graft.graft_query(Path("."), "q")["status"], "ok")

    @patch("graft.graft_impact")
    def test_blast_detailed_error_is_not_empty(self, mock_impact):
        mock_impact.return_value = {
            "ok": False, "status": "error", "error": "boom", "data": None,
        }
        res = graft.graft_blast_radius_detailed(Path("."), ["sym"])
        self.assertEqual(res["status"], "error")
        self.assertFalse(res["ok"])
        self.assertTrue(res["errors"])
        self.assertEqual(res["files"], [])

    @patch("graft.graft_impact")
    def test_blast_detailed_unavailable(self, mock_impact):
        mock_impact.return_value = {
            "ok": False, "status": "unavailable", "error": "no binary", "data": None,
        }
        res = graft.graft_blast_radius_detailed(Path("."), ["sym"])
        self.assertEqual(res["status"], "unavailable")

    @patch("graft.graft_impact")
    def test_blast_detailed_empty_and_compat_list(self, mock_impact):
        mock_impact.return_value = {
            "ok": True, "status": "empty", "data": {"matches": []}, "error": None,
        }
        res = graft.graft_blast_radius_detailed(Path("."), ["sym"])
        self.assertEqual(res["status"], "empty")
        self.assertTrue(res["ok"])
        self.assertEqual(res["files"], [])
        self.assertEqual(graft.graft_blast_radius(Path("."), ["sym"]), [])

    @patch("graft.graft_impact")
    def test_blast_detailed_ok_collects_files(self, mock_impact):
        mock_impact.return_value = {
            "ok": True,
            "status": "ok",
            "data": {"matches": [{"symbol": {"path": "src/a.py"}, "hits": [{"path": "src/b.py"}]}]},
            "error": None,
        }
        res = graft.graft_blast_radius_detailed(Path("."), ["sym"])
        self.assertEqual(res["status"], "ok")
        self.assertEqual(res["files"], ["src/a.py", "src/b.py"])


class GraftMcpServerTests(unittest.TestCase):
    def test_mcp_functions_wrap_graft(self):
        with patch("graft.graft_query") as mq, patch("graft.graft_impact") as mi, patch("graft.graft_symbols") as ms:
            mq.return_value = {"ok": True, "output": "results"}
            mi.return_value = {"ok": True, "data": {}}
            ms.return_value = {"ok": True, "output": "signatures"}

            r_q = mcp_server.graft_query("how to run?")
            self.assertTrue(r_q["ok"])

            r_i = mcp_server.graft_impact("some_symbol")
            self.assertTrue(r_i["ok"])

            r_s = mcp_server.graft_symbols("file.py")
            self.assertTrue(r_s["ok"])

    def test_mcp_validation(self):
        self.assertFalse(mcp_server.graft_query("")["ok"])
        self.assertFalse(mcp_server.graft_impact("")["ok"])
        self.assertFalse(mcp_server.graft_symbols("")["ok"])


if __name__ == "__main__":
    unittest.main()
