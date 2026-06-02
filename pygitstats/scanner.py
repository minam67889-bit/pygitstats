"""сканирование репозитория"""

from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path


def scan_repo(path, days=90):
    """
    Анализирует репозиторий, собирает метрики.

    path — путь до папки с .git
    days — сколько дней смотреть
    """
    from git import Repo, GitCommandError

    repo = Repo(Path(path).resolve())
    since = datetime.now(timezone.utc) - timedelta(days=days)

    try:
        commits = list(repo.iter_commits("HEAD", since=since))
    except (GitCommandError, ValueError):
        try:
            commits = list(repo.iter_commits("HEAD"))
        except (GitCommandError, ValueError):
            commits = []

    total = len(commits)

    if total == 0:
        return _empty(path)

    # ── авторы ──
    authors = Counter()
    emails = {}
    for c in commits:
        n = c.author.name or "Unknown"
        authors[n] += 1
        emails[n] = c.author.email or ""

    # активные за 30 дней
    cutoff = datetime.now(timezone.utc) - timedelta(days=30)
    active = set()
    for c in commits:
        if c.committed_datetime and c.committed_datetime >= cutoff:
            active.add(c.author.name or "Unknown")

    # топ
    gt = sum(authors.values()) or 1
    top = []
    for name, cnt in authors.most_common(20):
        top.append({
            "name": name,
            "email": emails.get(name, ""),
            "commits": cnt,
            "pct": round(cnt / gt * 100, 1),
        })

    # bus factor
    sc = sorted(authors.values(), reverse=True)
    acc = 0
    bf = 0
    for v in sc:
        acc += v
        bf += 1
        if acc / gt >= 0.5:
            break

    # строки
    added = 0
    removed = 0
    for c in commits:
        if not c.parents:
            continue
        try:
            s = c.stats.total
            added += s.get("insertions", 0)
            removed += s.get("deletions", 0)
        except Exception:
            pass

    span = max((commits[0].committed_datetime - commits[-1].committed_datetime).days, 1) if total > 1 else 1

    return {
        "repo": str(Path(path).resolve()),
        "total_commits": total,
        "total_authors": len(authors),
        "active_30d": len(active),
        "bus_factor": bf,
        "added": added,
        "removed": removed,
        "avg_per_day": round(total / span, 1),
        "top": top,
        "top_name": top[0]["name"] if top else "—",
        "days": days,
    }


def _empty(path):
    return {
        "repo": str(Path(path).resolve()),
        "total_commits": 0,
        "total_authors": 0,
        "active_30d": 0,
        "bus_factor": 0,
        "added": 0,
        "removed": 0,
        "avg_per_day": 0.0,
        "top": [],
        "top_name": "—",
        "days": 0,
    }
