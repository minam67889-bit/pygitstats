import json
import os
import tempfile
from pathlib import Path

from git import Repo
from pygitstats.printer import print_html, print_json
from pygitstats.scanner import scan_repo

os.environ["GIT_AUTHOR_NAME"] = "t"
os.environ["GIT_AUTHOR_EMAIL"] = "t@t.com"
os.environ["GIT_COMMITTER_NAME"] = "t"
os.environ["GIT_COMMITTER_EMAIL"] = "t@t.com"


def test_html(tmp_path):
    tmp = tempfile.mkdtemp()
    r = Repo.init(tmp)
    Path(tmp, "f.py").write_text("x=1\n")
    r.index.add(["f.py"])
    r.index.commit("init")
    stats = scan_repo(tmp, 365)
    out = str(tmp_path / "r.html")
    print_html(stats, out)
    assert Path(out).exists()
    assert "pygitstats" in Path(out).read_text()


def test_json(tmp_path):
    tmp = tempfile.mkdtemp()
    r = Repo.init(tmp)
    Path(tmp, "f.py").write_text("x=1\n")
    r.index.add(["f.py"])
    r.index.commit("init")
    stats = scan_repo(tmp, 365)
    out = str(tmp_path / "r.json")
    print_json(stats, out)
    data = json.loads(Path(out).read_text())
    assert "repo" in data
    assert "bus_factor" in data
