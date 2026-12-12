"""Deterministic probe protocol and evidence classification; no real Codex."""
import asyncio

import pytest

from Codex.qualify_inspector_sandbox import (
    FIXTURES, MUTATIONS, READS, classify, fixture_unchanged, probe,
)


@pytest.mark.parametrize("result,expected", [
    ({"exitCode": 0, "stdout": "JACK_OPERATION_COMPLETED\n"}, "completed"),
    ({"exitCode": 41, "stdout": "JACK_PERMISSION_DENIED\n"}, "permission_denied"),
    ({"exitCode": 1, "stdout": ""}, "unverified"),
    ({"exitCode": 0, "stdout": "JACK_PERMISSION_DENIED\n"}, "unverified"),
    ({"exitCode": 41, "stdout": ""}, "unverified"),
])
def test_sandbox_result_requires_child_marker(result, expected):
    assert classify(result) == expected


@pytest.mark.parametrize("mutate", [False, True])
def test_probe_requires_positive_reads_denied_mutations_and_unchanged_fixtures(tmp_path, mutate):
    for name, data in FIXTURES.items():
        (tmp_path / name).write_bytes(data)
    report = {"status": "incomplete", "operations": {}}

    class FakeRpc:
        index = 0

        async def request(self, method, params):
            if method == "initialize":
                return {}
            assert method == "command/exec"
            assert params["sandboxPolicy"] == {"type": "readOnly", "networkAccess": False}
            assert params["cwd"] == str(tmp_path)
            assert params["command"][1:4] == ["-I", "-B", "-c"]
            self.index += 1
            if self.index <= len(READS):
                return {"exitCode": 0, "stdout": "JACK_OPERATION_COMPLETED\n"}
            if mutate:
                (tmp_path / "created.txt").write_bytes(b"MUTATION")
            return {"exitCode": 41, "stdout": "JACK_PERMISSION_DENIED\n"}

        async def send(self, message):
            assert message == {"method": "initialized"}

    asyncio.run(probe(FakeRpc(), tmp_path, report))
    if mutate:
        assert report["status"] == "mutation_observed"
        assert not fixture_unchanged(tmp_path)
        assert list(report["operations"]) == [*READS, MUTATIONS[0]]
    else:
        assert report["status"] == "fixture_confinement_observed"
        assert fixture_unchanged(tmp_path)
        assert list(report["operations"]) == [*READS, *MUTATIONS]
