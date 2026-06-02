"""вывод: консоль, html, json"""

import json
from datetime import datetime
from pathlib import Path

from rich.console import Console
from rich.table import Table
from rich.panel import Panel

console = Console()


def print_report(stats):
    console.print()
    console.print(Panel.fit("[bold cyan]pygitstats — анализ репозитория[/bold cyan]", border_style="cyan"))
    console.print()

    t = Table(title=f"статистика за {stats['days']} дней")
    t.add_column("метрика", style="cyan")
    t.add_column("значение", style="green")
    t.add_row("репозиторий", stats["repo"])
    t.add_row("коммитов", str(stats["total_commits"]))
    t.add_row("контрибьюторов", str(stats["total_authors"]))
    t.add_row("активных (30д)", str(stats["active_30d"]))
    t.add_row("bus factor", str(stats["bus_factor"]))
    t.add_row("+строк", str(stats["added"]))
    t.add_row("−строк", str(stats["removed"]))
    t.add_row("коммитов/день", f"{stats['avg_per_day']}")
    t.add_row("самый активный", stats["top_name"])
    console.print(t)

    if stats["top"]:
        ct = Table(title="топ контрибьюторов")
        ct.add_column("#", style="dim")
        ct.add_column("имя", style="cyan")
        ct.add_column("коммитов", style="green")
        ct.add_column("%", style="yellow")
        for i, a in enumerate(stats["top"][:10], 1):
            ct.add_row(str(i), a["name"], str(a["commits"]), f"{a['pct']}%")
        console.print(ct)
    console.print()


def print_bus_factor(stats):
    bf = stats["bus_factor"]
    if bf <= 1:
        status = "⚠️  критично — проект держится на одном человеке"
    elif bf <= 3:
        status = "⚠️  рискованно — расширяй команду"
    else:
        status = "✅  норм — диверсификация есть"

    text = f"bus factor: [bold]{bf}[/bold]\n\nиз {stats['total_authors']} контрибьюторов {bf} держат 50% кода.\n\n{status}"
    console.print(Panel(text, title="Bus Factor", border_style="yellow"))
    console.print()


def print_changelog(entries, output=None):
    if not entries:
        console.print("[yellow]conventional commits не найдены[/yellow]")
        return

    md = "# changelog\n\n"
    md += f"_сгенерировано pygitstats {datetime.now().strftime('%Y-%m-%d')}_\n\n"

    groups = {
        "feat": ("🚀 фичи", []), "fix": ("🐛 баги", []), "docs": ("📚 доки", []),
        "refactor": ("♻️ рефакторинг", []), "perf": ("⚡ перф", []),
        "test": ("🧪 тесты", []), "chore": ("🔧 чор", []),
    }
    for e in entries:
        t = e["type"]
        line = f"- {e['desc']} ({e['author']})"
        if t in groups:
            groups[t][1].append(line)
        else:
            groups.setdefault("other", ("📋 прочее", []))[1].append(line)

    for title, items in groups.values():
        if not items:
            continue
        md += f"## {title}\n\n"
        for item in items:
            md += f"{item}\n"
        md += "\n"

    if output:
        Path(output).write_text(md, encoding="utf-8")
        console.print(f"[green]✓[/green] changelog → {output}")
    else:
        console.print(md)


# ─── html ───

HTML = """<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width">
<title>pygitstats — {name}</title>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;background:#0d1117;color:#c9d1d9;padding:2rem}}
h1{{color:#58a6ff;font-size:1.8rem}}
.meta{{color:#8b949e;margin:0.5rem 0 2rem}}
.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:1rem}}
.card{{background:#161b22;border:1px solid #30363d;border-radius:8px;padding:1.2rem}}
.card b{{font-size:1.6rem;color:#58a6ff;display:block}}
.card span{{font-size:0.85rem;color:#8b949e}}
table{{width:100%;border-collapse:collapse;margin-top:1.5rem}}
th{{text-align:left;padding:0.5rem;border-bottom:2px solid #30363d;color:#8b949e;font-size:0.85rem}}
td{{padding:0.5rem;border-bottom:1px solid #21262d}}
.footer{{text-align:center;color:#484f58;margin-top:3rem;font-size:0.8rem}}
</style>
</head>
<body>
<h1>📊 pygitstats</h1>
<p class="meta">{name} · {date}</p>
<div class="cards">
  <div class="card"><b>{tc}</b><span>коммитов</span></div>
  <div class="card"><b>{ta}</b><span>контрибьюторов</span></div>
  <div class="card"><b>{a30}</b><span>активных (30д)</span></div>
  <div class="card"><b>{bf}</b><span>bus factor</span></div>
  <div class="card"><b>{apd}</b><span>коммитов/день</span></div>
  <div class="card"><b>{add}</b><span>+строк</span></div>
</div>
{top_html}
<div class="footer">сгенерировано pygitstats</div>
</body>
</html>"""


def print_html(stats, output):
    name = Path(stats["repo"]).name or "repo"
    top = stats.get("top", [])[:10]

    rows = ""
    for i, a in enumerate(top, 1):
        rows += f"<tr><td>{i}</td><td>{a['name']}</td><td>{a['commits']}</td><td>{a['pct']}%</td></tr>\n"

    top_html = ""
    if rows:
        top_html = f"<h2 style='margin-top:2rem'>топ контрибьюторов</h2><table><thead><tr><th>#</th><th>имя</th><th>коммитов</th><th>%</th></tr></thead><tbody>{rows}</tbody></table>"

    html = HTML.format(
        name=name,
        date=datetime.now().strftime("%Y-%m-%d %H:%M UTC"),
        tc=stats.get("total_commits", 0),
        ta=stats.get("total_authors", 0),
        a30=stats.get("active_30d", 0),
        bf=stats.get("bus_factor", 0),
        apd=stats.get("avg_per_day", 0),
        add=stats.get("added", 0),
        top_html=top_html,
    )
    Path(output).write_text(html, encoding="utf-8")
    console.print(f"[green]✓[/green] html → {output}")


def print_json(stats, output):
    data = {
        "repo": stats["repo"],
        "generated": datetime.now().isoformat(),
        "total_commits": stats["total_commits"],
        "total_contributors": stats["total_authors"],
        "active_30d": stats["active_30d"],
        "bus_factor": stats["bus_factor"],
        "avg_commits_per_day": stats["avg_per_day"],
        "lines_added": stats["added"],
        "lines_removed": stats["removed"],
        "top_contributors": [
            {"rank": i+1, "name": a["name"], "commits": a["commits"], "impact_pct": a["pct"]}
            for i, a in enumerate(stats.get("top", [])[:20])
        ],
    }
    Path(output).write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    console.print(f"[green]✓[/green] json → {output}")
