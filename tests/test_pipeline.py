import numpy as np

from reindexed import pipeline, simulate
from reindexed.cli import main
from reindexed.config import Cell, Experiment


def test_simulated_frame_is_indexed(tmp_path):
    truth = simulate.dataset(tmp_path, n_frames=1, seed=11)
    s = pipeline.new_session(Cell(), Experiment(), pipeline.Params(jobs=1))
    path = next(tmp_path.glob("*.tif"))
    r = pipeline.process_frame(path, s.cell, s.exp, s.op, s.metric_group, s.params)
    ix = r.indexing
    assert r.quality.keep and ix.ok
    assert ix.n_indexed >= 0.8 * ix.n_spots
    assert ix.rms_px < 1.0
    assert ix.chance_corrected > 0.5
    assert abs(ix.scale - 1) < 0.01
    t = truth["frames"]["sim0000"]
    assert r.table is not None and len(r.table) > 0.8 * len(t["xy"])


def test_end_to_end_on_simulated_data(tmp_path):
    frames = tmp_path / "frames"
    truth = simulate.dataset(frames, n_frames=14, seed=5, n_empty=1)
    hkl = tmp_path / "out.hkl"
    s = pipeline.run(frames, Cell(), Experiment(), pipeline.Params(jobs=1), hkl, tmp_path / "report",
                     log=lambda m: None)
    assert s.merged is not None
    lines = hkl.read_text().splitlines()
    assert len(lines) > 200 and lines[-1].split()[:3] == ["0", "0", "0"]
    for name in ("report.md", "report.json", "frames.csv", "unmerged.csv"):
        assert (tmp_path / "report" / name).exists()
    rows = pipeline.frame_rows(s)
    assert sum(not r["keep"] for r in rows) == 1                 # the empty frame
    sc = simulate.score(s, truth)
    assert sc["frames_scored"] >= 12 and sc["consistency"] >= 0.9
    assert s.stats["cc_half"]["cc_half"] > 0.3
    assert abs(s.stats["theta_check"]["relative_deficit"]) < 1e-6


def test_cli_pseudosym(capsys):
    assert main(["pseudosym"]) == 0
    out = capsys.readouterr().out
    assert "(h,k,l) -> (l,-k,h)" in out


def test_agent_tools_without_network(tmp_path):
    from reindexed.agent import TOOLS, Tools

    frames = tmp_path / "frames"
    simulate.dataset(frames, n_frames=6, seed=2)
    s = pipeline.run(frames, Cell(), Experiment(), pipeline.Params(jobs=1), tmp_path / "o.hkl",
                     tmp_path / "r", log=lambda m: None)
    t = Tools(s, tmp_path / "o.hkl", tmp_path / "r")
    assert {x["name"] for x in TOOLS} == {"get_summary", "list_flagged_frames", "get_frame", "rerun_frame",
                                          "exclude_frame", "include_frame", "finalize_and_report"}
    assert t.call("get_summary", {})["frames"]["total"] == 6
    f = sorted(s.results)[0]
    assert t.call("get_frame", {"frame": f})["frame"] == f
    r = t.call("rerun_frame", {"frame": f, "nstrong": 18})
    assert r["kept"] in ("old", "new")
    t.call("exclude_frame", {"frame": f, "reason": "test"})
    out = t.call("finalize_and_report", {})
    assert out["frames"]["excluded_from_merge"] >= 1
    assert np.isfinite(out["merging"]["n_unique"])


def test_agent_loop_with_a_fake_client(tmp_path, monkeypatch):
    """The tool loop runs tools, handles end_turn and writes the review (no network)."""
    import sys
    import types
    from types import SimpleNamespace as NS

    from reindexed import agent

    calls = []

    class FakeMessages:
        def create(self, **kw):
            calls.append(kw)
            if len(calls) == 1:
                return NS(stop_reason="tool_use", content=[
                    NS(type="tool_use", id="t1", name="get_summary", input={}),
                    NS(type="tool_use", id="t2", name="get_frame", input={"frame": "nope"})])
            return NS(stop_reason="end_turn", content=[NS(type="text", text="## Review\nAll good.")])

    fake = types.ModuleType("anthropic")
    fake.Anthropic = lambda: NS(beta=NS(messages=FakeMessages()))
    monkeypatch.setitem(sys.modules, "anthropic", fake)

    frames = tmp_path / "frames"
    simulate.dataset(frames, n_frames=4, seed=4)
    s = pipeline.run(frames, Cell(), Experiment(), pipeline.Params(jobs=1), tmp_path / "o.hkl",
                     tmp_path / "r", log=lambda m: None)
    text = agent.supervise(s, tmp_path / "o.hkl", tmp_path / "r")
    assert "All good." in text and (tmp_path / "r" / "agent_review.md").exists()
    assert calls[0]["model"] == "claude-opus-5-5" and calls[0]["fallbacks"] == "default"
    assert "server-side-fallback-2026-07-01" in calls[0]["betas"]
    results = calls[1]["messages"][2]["content"]      # user turn with the tool results
    assert results[0]["tool_use_id"] == "t1" and "frames" in results[0]["content"]
    assert "unknown frame" in results[1]["content"]
