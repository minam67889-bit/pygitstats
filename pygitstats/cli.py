import sys
import re
from pathlib import Path

import click

from pygitstats._version import __version__
from pygitstats.scanner import scan_repo
from pygitstats.printer import (
    print_report, print_bus_factor, print_changelog,
    print_html, print_json,
)


@click.group()
@click.version_option(__version__, "--version", "-v")
def cli():
    pass


@cli.command()
@click.option("--path", "-p", default=".")
@click.option("--days", "-d", default=90, type=int)
def scan(path, days):
    """полный анализ репозитория"""
    _check_git(path)
    stats = scan_repo(path, days)
    print_report(stats)


@cli.command()
@click.option("--path", "-p", default=".")
def bus_factor(path):
    """bus factor — сколько человек держат проект"""
    _check_git(path)
    stats = scan_repo(path, 365)
    print_bus_factor(stats)


@cli.command()
@click.option("--path", "-p", default=".")
@click.option("--since", default=None, help="тег или коммит")
@click.option("--output", "-o", default=None)
def changelog(path, since, output):
    """собрать changelog из conventional commits"""
    _check_git(path)
    entries = _fetch_changelog(path, since)
    print_changelog(entries, output)


@cli.command()
@click.option("--path", "-p", default=".")
@click.option("--fmt", default="html", type=click.Choice(["html", "json"]))
@click.option("--output", "-o", default=None)
def report(path, fmt, output):
    """сгенерировать отчёт (html/json)"""
    _check_git(path)
    stats = scan_repo(path, 365)
    out = output or f"pygitstats_report.{fmt}"
    if fmt == "html":
        print_html(stats, out)
    else:
        print_json(stats, out)
    click.echo(f"✓ отчёт сохранён: {out}")


def entry():
    return cli()


def _check_git(path):
    if not (Path(path).resolve() / ".git").exists():
        click.echo("ошибка: не гит-репозиторий. укажи --path", err=True)
        sys.exit(1)


def _fetch_changelog(path, since_tag=None):
    from git import Repo
    repo = Repo(Path(path).resolve())
    args = ["HEAD"]
    if since_tag:
        try:
            repo.rev_parse(since_tag)
            args = [f"{since_tag}..HEAD"]
        except Exception:
            pass

    pat = re.compile(
        r"^(?P<type>feat|fix|docs|style|refactor|perf|test|chore|build|ci|revert)"
        r"(?:\((?P<scope>[^)]*)\))?:\s*(?P<desc>.+)$",
        re.I,
    )

    entries = []
    for c in repo.iter_commits(*args):
        msg = (c.message or "").strip().split("\n")[0]
        m = pat.match(msg)
        if not m:
            continue
        entries.append({
            "type": m.group("type").lower(),
            "scope": m.group("scope") or "",
            "desc": m.group("desc").strip(),
            "author": c.author.name or "?",
            "hash": c.hexsha[:7],
            "date": c.committed_datetime.strftime("%Y-%m-%d") if c.committed_datetime else "",
        })
    return entries


if __name__ == "__main__":
    entry()
