"""Public CLI/MCP interface evidence in disposable projects.

The unit suites cover routing and validation internally; these tests use the
public subprocess entries against a disposable installed-layout fixture and
compare what the CLI and the real MCP stdio surface observe there.
"""
import asyncio
import json
import subprocess
import sys
import unittest
from pathlib import Path

from test_scenarios import ScenarioFixture, write_result

try:
    import mcp  # noqa: F401
    import mcp_types  # noqa: F401
except ImportError:
    HAVE_SDK = False
else:
    HAVE_SDK = True

LEDGER_COLS = ["ID", "Title", "Stage", "Role", "Tool", "Status", "Depends on",
               "Commit / artifact", "Notes", "Updated"]


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


async def mcp_session(server_py, calls):
    from mcp import Client
    from mcp.client.stdio import StdioServerParameters

    async with Client(StdioServerParameters(command=sys.executable, args=[str(server_py)])) as client:
        tools = await client.list_tools()
        out = []
        for name, args in calls:
            result = await client.call_tool(name, args)
            payload = getattr(result, "structured_content", None)
            if not isinstance(payload, dict):
                text = "".join(getattr(block, "text", "") for block in result.content)
                try:
                    payload = json.loads(text)
                except (TypeError, ValueError):
                    payload = {"_text": text}
            out.append(payload)
    return sorted(tool.name for tool in tools.tools), out


class PublicInterfaceFixture(ScenarioFixture):
    def cli(self, project, *args, timeout=45):
        return subprocess.run(
            [sys.executable, str(self.flow / "tools" / "cli.py"), "--project", str(project), *args],
            cwd=self.root, env=self.env, capture_output=True, text=True,
            encoding="utf-8", errors="replace", timeout=timeout)

    def nested_project_dir(self):
        nested = self.root / "nested project" / "deeper"
        nested.mkdir(parents=True, exist_ok=True)
        return nested

    def write_interface_task(self):
        self.make_task(
            "public-interface", "Public interface fixture",
            "write the public interface marker through the normal worker lifecycle.",
            allowed="- `src/interface.txt` - the only product file the worker may change\n",
            criteria="- [ ] X-01: src/interface.txt carries the public interface marker\n",
            checks="- `python check_interface.py` - fixture marker check\n",
            files={
                "src/interface.txt": "before\n",
                "check_interface.py": ("from pathlib import Path\n"
                                       "import sys\n"
                                       "text = Path('src/interface.txt').read_text(encoding='utf-8')\n"
                                       "sys.exit(0 if 'public interface' in text else 1)\n"),
            })

    def complete_cli_lifecycle(self):
        self.write_interface_task()
        nested = self.nested_project_dir()
        result = write_result("- src/interface.txt - public marker written\n",
                              "- X-01: pass - evidence: src/interface.txt\n")
        self.fake_devin(
            'Path("src/interface.txt").write_text("public interface\\n", encoding="utf-8")\n'
            'git("add", "-A")\n'
            'git("commit", "-qm", "write the public interface marker")\n'
            'open(TASK, "a", encoding="utf-8").write(' + repr(result) + '.format(sha=sha()))\n')
        run = self.cli(nested, "run", "T-001", "--role", "developer")
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)
        attempt = self.wait_done()
        self.assertEqual((attempt["status"], attempt["stopReason"]), ("exited", "completed"))
        return nested


class CliPublicLifecycleTests(PublicInterfaceFixture):
    def test_cli_subprocess_lifecycle_passthrough_and_exit_codes(self):
        nested = self.complete_cli_lifecycle()

        verify = self.cli(nested, "gate", "verify", "T-001")
        self.assertEqual(verify.returncode, 0, verify.stdout + verify.stderr)
        self.assertIn("PASS", verify.stdout)

        done_json = Path(self.tmp.name) / "done result.json"
        done = self.cli(nested, "done", "T-001", "--out", str(done_json))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        done_data = json.loads(done_json.read_text(encoding="utf-8"))
        self.assertTrue(done_data["ok"], done_data)
        self.assertEqual(done_data["criteria"], {"X-01": "pass"})

        review = self.cli(nested, "ledger", "set", "T-001", "--status", "review")
        self.assertEqual(review.returncode, 0, review.stdout + review.stderr)
        accepted = self.cli(nested, "accept", "T-001", timeout=90)
        self.assertEqual(accepted.returncode, 0, accepted.stdout + accepted.stderr)
        shown = self.cli(nested, "ledger", "show", "T-001")
        self.assertEqual(shown.returncode, 0, shown.stdout + shown.stderr)
        self.assertEqual(cells(shown.stdout)[0], "T-001")
        self.assertEqual(cells(shown.stdout)[5], "done")
        self.assertFalse(self.wt.exists(), "acceptance cleans up the task worktree")

        title = "Interface audit with spaces"
        added = self.cli(nested, "ledger", "add", "T-002", "--title", title,
                         "--stage", "5", "--role", "tester", "--tool", "devin",
                         "--status", "ready")
        self.assertEqual(added.returncode, 0, added.stdout + added.stderr)
        self.assertEqual(cells(added.stdout)[1], title)
        shown_added = self.cli(nested, "ledger", "show", "T-002")
        self.assertEqual(cells(shown_added.stdout)[1], title)

        missing = self.cli(nested, "gate", "task", "T-999")
        self.assertEqual(missing.returncode, 2, missing.stdout + missing.stderr)
        self.assertIn("not found", missing.stderr)

        mismatch = self.cli(nested, "run", "T-001", "--role", "tester")
        self.assertEqual(mismatch.returncode, 1, mismatch.stdout + mismatch.stderr)
        self.assertIn("refused", mismatch.stderr)

        outside = self.cli(Path(self.tmp.name) / "outside", "ledger", "show")
        self.assertEqual(outside.returncode, 2, outside.stdout + outside.stderr)
        self.assertIn("no installed AgentFlow project", outside.stderr)


@unittest.skipUnless(HAVE_SDK, "optional mcp SDK is not installed in this interpreter")
class McpPublicSurfaceTests(PublicInterfaceFixture):
    def test_mcp_stdio_and_cli_observations_agree_with_fixture_state(self):
        self.write_interface_task()
        nested = self.nested_project_dir()
        blocked = self.cli(nested, "ledger", "set", "T-001", "--status", "blocked",
                           "--notes", "interface probe")
        self.assertEqual(blocked.returncode, 0, blocked.stdout + blocked.stderr)

        cli_ledger = self.cli(nested, "ledger", "show", "T-001")
        self.assertEqual(cli_ledger.returncode, 0, cli_ledger.stdout + cli_ledger.stderr)
        cli_row = cells(cli_ledger.stdout)
        ledger_lines = (self.flow / "state" / "tasks.md").read_text(encoding="utf-8").splitlines()
        file_row = cells(next(line for line in ledger_lines if line.startswith("| T-001 |")))
        self.assertEqual(cli_row, file_row)

        cli_gate_json = Path(self.tmp.name) / "cli gate task.json"
        cli_gate = self.cli(nested, "gate", "task", "T-001", "--out", str(cli_gate_json))
        self.assertEqual(cli_gate.returncode, 0, cli_gate.stdout + cli_gate.stderr)
        cli_evidence = json.loads(cli_gate_json.read_text(encoding="utf-8"))

        server_py = self.flow / "tools" / "mcp_server.py"
        tools, payloads = asyncio.run(mcp_session(server_py, [
            ("agentflow_status", {}),
            ("agentflow_query_ledger", {"limit": 10, "filter_role": "developer"}),
            ("agentflow_get_task", {"task_id": "T-001"}),
            ("agentflow_run_gate", {"task_id": "T-001", "check_type": "task"}),
        ]))
        self.assertIn("agentflow_status", tools)
        self.assertIn("agentflow_query_ledger", tools)
        self.assertIn("agentflow_get_task", tools)
        self.assertIn("agentflow_run_gate", tools)

        status, ledger_payload, task_payload, gate_payload = payloads
        self.assertTrue(status["ok"], status)
        open_rows = {row["id"]: row for row in status["tasks"]["open"]}
        self.assertEqual(open_rows["T-001"]["status"], "blocked")

        self.assertTrue(ledger_payload["ok"], ledger_payload)
        mcp_row = next(row for row in ledger_payload["tasks"] if row["ID"] == "T-001")
        self.assertEqual([mcp_row[col] for col in LEDGER_COLS], file_row)

        task_text = self.task_file().read_text(encoding="utf-8")
        self.assertTrue(task_payload["ok"], task_payload)
        self.assertEqual(task_payload["content"], task_text)
        self.assertEqual(task_payload["file"], ".agentsflower/tasks/T-001-task.md")

        self.assertTrue(gate_payload["ok"], gate_payload)
        self.assertEqual(gate_payload["exit_code"], 0)
        self.assertEqual(gate_payload["evidence"], cli_evidence)


if __name__ == "__main__":
    unittest.main()
