import os
import tempfile
from pathlib import Path

from git import Repo
from pygitstats.printer import print_bus_factor, print_changelog, print_report
from pygitstats.scanner import scan_repo

os.environ["GIT_AUTHOR_NAME"] = "t"
os.environ["GIT_AUTHOR_EMAIL"] = "t@t.com"
os.environ["GIT_COMMITTER_NAME"] = "t"
os.environ["GIT_COMMITTER_EMAIL"] = "t@t.com"


def _mk():
    tmp = tempfile.mkdtemp()
    r = Repo.init(tmp)
    Path(tmp, "f.py").write_text("x=1\n")
    r.index.add(["f.py"])
    r.index.commit("init")
    Path(tmp, "f.py").write_text("x=2\n")
    r.index.add(["f.py"])
    r.index.commit("fix: bump")
    return r


def test_report():
    print_report(scan_repo(_mk().working_dir, 365))


def test_bus():
    print_bus_factor(scan_repo(_mk().working_dir, 365))


def test_changelog_empty():
    print_changelog([])


def test_changelog_entries():
    print_changelog([
        {"type": "feat", "desc": "x", "author": "v", "scope": "", "hash": "a", "date": "2026-01-01"},
        {"type": "fix", "desc": "y", "author": "p", "scope": "", "hash": "b", "date": "2026-01-02"},
    ])
