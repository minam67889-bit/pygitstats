"""тесты pygitstats"""

import os
import tempfile
from pathlib import Path

import pytest
from git import Repo

from pygitstats.scanner import scan_repo
from pygitstats.cli import _fetch_changelog


@pytest.fixture
def repo():
    os.environ["GIT_AUTHOR_NAME"] = "tester"
    os.environ["GIT_AUTHOR_EMAIL"] = "t@t.com"
    os.environ["GIT_COMMITTER_NAME"] = "tester"
    os.environ["GIT_COMMITTER_EMAIL"] = "t@t.com"

    tmp = tempfile.mkdtemp()
    r = Repo.init(tmp)
    Path(tmp, "readme.md").write_text("# hi\n")
    r.index.add(["readme.md"])
    r.index.commit("init")
    Path(tmp, "main.py").write_text("def f():\n  pass\n")
    r.index.add(["main.py"])
    r.index.commit("feat: add f")
    Path(tmp, "main.py").write_text("def f(x=1):\n  return x\n")
    r.index.add(["main.py"])
    r.index.commit("fix: default param")
    Path(tmp, "docs.md").write_text("# docs\n")
    r.index.add(["docs.md"])
    r.index.commit("docs: add docs")
    return r


def test_counts(repo):
    s = scan_repo(repo.working_dir, 365)
    assert s["total_commits"] == 4


def test_authors(repo):
    s = scan_repo(repo.working_dir, 365)
    assert s["total_authors"] == 1


def test_bus_factor(repo):
    s = scan_repo(repo.working_dir, 365)
    assert s["bus_factor"] == 1


def test_top(repo):
    s = scan_repo(repo.working_dir, 365)
    assert s["top_name"] == "tester"


def test_changelog(repo):
    e = _fetch_changelog(repo.working_dir)
    assert len(e) == 3
    assert "feat" in [x["type"] for x in e]


def test_lines(repo):
    s = scan_repo(repo.working_dir, 365)
    assert s["added"] > 0
