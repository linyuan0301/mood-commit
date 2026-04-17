#!/usr/bin/env python3
"""mood-commit: turn your feelings into git commit messages."""

import random
import re
from datetime import datetime
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich import box

console = Console()
LOG_FILE = Path.home() / ".mood_commits.log"

ZH_MAP = {
    "焦虑": "anxiety",     "咖啡": "coffee",      "代码": "coding",
    "下雨": "rain",        "开心": "joy",          "难过": "sadness",
    "疲惫": "exhaustion",  "睡眠": "sleep",        "工作": "work",
    "会议": "meetings",    "截止": "deadline",     "截止日期": "deadline",
    "阳光": "sunshine",    "冷": "cold",           "热": "heat",
    "风": "wind",          "雪": "snow",           "压力": "stress",
    "放松": "chill",       "无聊": "boredom",      "兴奋": "excitement",
    "孤独": "loneliness",  "感恩": "gratitude",    "迷茫": "confusion",
    "清醒": "clarity",     "茶": "tea",            "啤酒": "beer",
    "零食": "snacks",      "熬夜": "late-night",   "读书": "reading",
    "电影": "movies",      "游戏": "gaming",       "健身": "gym",
    "朋友": "friends",     "家人": "family",       "猫": "cat",
    "狗": "dog",           "音乐": "music",        "跑步": "running",
    "午饭": "lunch",       "外卖": "takeout",      "测试": "testing",
    "部署": "deploy",      "bug": "bugs",
}

CONVENTIONAL = [
    "feat(mood): survived another day powered by {0} and {1}",
    "fix(mood): patched emotional state — {0} resolved, {1} still open",
    "chore(mood): daily maintenance commit — {joined}",
    "perf(mood): reduced {0} latency via strategic {1} deployment",
    "refactor(mood): restructured today around {0}; {1} introduced as tech debt",
    "docs(mood): annotated today with {joined}",
    "test(mood): QA pass on {0}-driven {1} pipeline",
    "style(mood): vibes linted — {joined}",
    "ci(mood): {0} checks green; {1} still flaky but shipping",
    "revert(mood): attempted to revert {0}, ended up deepening {1}",
]

SEMVER = [
    "PATCH: emotional state updated — {0} resolved, {1} still pending",
    "MINOR: new coping mechanism shipped [{joined}]",
    "HOTFIX: {0} overflow — {1} applied as emergency workaround",
    "PATCH: {0} dependency pinned; {1} bumped to latest",
    "BREAKING: {1} deprecated in favor of {0}-first approach",
    "MAJOR: full emotional rewrite — {joined}",
    "MINOR: {0} support added; {1} compatibility maintained",
    "PATCH: regression in {1} masked by {0} — now surfaced and fixed",
]

PR_TITLE = [
    "[MERGED] Today's {0} arc, fueled by {1}",
    "[WIP] Still processing {0}, blocked on {1} resolution",
    "[REVIEW] {joined} — feedback welcome",
    "[CLOSED] Resolved today's {0} incident via {1} strategy",
    "[DRAFT] Spike: {0}-driven approach to {1}",
    "[SQUASHED] {joined} — all of it, one messy commit",
    "[CHERRY-PICK] Imported {0} from yesterday; {1} newly introduced",
    "[CONFLICT] {0} vs {1} — cannot auto-merge, manual intervention required",
]

STYLES: dict[str, list[str]] = {
    "conventional": CONVENTIONAL,
    "semver": SEMVER,
    "pr": PR_TITLE,
}
STYLE_COLORS = {"conventional": "cyan", "semver": "green", "pr": "yellow"}
STYLE_LABELS = {
    "conventional": "[cyan]conventional[/cyan]",
    "semver":       "[green]semver[/green]",
    "pr":           "[yellow]PR title[/yellow]",
}


def translate(word: str) -> str:
    return ZH_MAP.get(word.strip(), word.strip())


def parse_keywords(tokens: tuple[str, ...]) -> list[str]:
    words: list[str] = []
    for token in tokens:
        for part in re.split(r"[,，、/\s]+", token.strip()):
            if part:
                words.append(translate(part))
    return words or ["feelings"]


def humanize_list(items: list[str]) -> str:
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} and {items[1]}"
    return ", ".join(items[:-1]) + f", and {items[-1]}"


def generate_message(keywords: list[str], style: str | None = None) -> tuple[str, str]:
    if not style:
        style = random.choice(list(STYLES.keys()))
    tmpl = random.choice(STYLES[style])
    kw = keywords[:]
    while len(kw) < 2:
        kw = kw + kw
    return tmpl.format(*kw, joined=humanize_list(keywords)), style


def append_log(keywords: list[str], message: str, style: str) -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M")
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write(f"{ts}\t{style}\t{','.join(keywords)}\t{message}\n")


# Custom group: routes unknown first args to the 'new' subcommand so that
# `mood-commit KEYWORDS` works without an explicit subcommand name.
class MoodGroup(click.Group):
    def resolve_command(
        self, ctx: click.Context, args: list[str]
    ) -> tuple[str | None, click.Command | None, list[str]]:
        if not args:
            return None, None, args
        # If first arg is a known command, route normally.
        if args[0] in self.commands:
            return super().resolve_command(ctx, args)
        # Otherwise default to 'new', passing args untouched (no cmd name to strip).
        return "new", self.commands["new"], args


@click.group(
    cls=MoodGroup,
    context_settings={"ignore_unknown_options": True, "allow_extra_args": True},
)
@click.pass_context
def cli(ctx: click.Context) -> None:
    """mood-commit: turn your feelings into git commit messages.

    \b
    Examples:
      mood-commit 焦虑 咖啡 代码 下雨
      mood-commit anxiety coffee rain --style pr
      mood-commit 压力 熬夜 --no-save
      mood-commit log
      mood-commit log -n 10
    """
    if ctx.invoked_subcommand is None:
        click.echo(ctx.get_help())


@cli.command("new", hidden=True)
@click.argument("keywords", nargs=-1, required=True)
@click.option(
    "--style", "-s",
    type=click.Choice(["conventional", "semver", "pr"]),
    default=None,
    help="Template style (default: random).",
)
@click.option("--no-save", "no_save", is_flag=True, help="Skip appending to log file.")
@click.option("--copy", "-c", is_flag=True, help="Copy message to clipboard (macOS).")
def new_cmd(keywords: tuple[str, ...], style: str | None, no_save: bool, copy: bool) -> None:
    """Generate a mood commit message from keywords."""
    kw_list = parse_keywords(keywords)
    message, used_style = generate_message(kw_list, style)

    console.print()
    console.print(f"  {STYLE_LABELS[used_style]}  [bold white]{message}[/bold white]")
    console.print()

    if not no_save:
        append_log(kw_list, message, used_style)
        console.print(f"  [dim]✓ logged → {LOG_FILE}[/dim]")
        console.print()

    if copy:
        try:
            import subprocess
            subprocess.run(["pbcopy"], input=message.encode(), check=True)
            console.print("  [dim]✓ copied to clipboard[/dim]")
            console.print()
        except Exception:
            console.print("  [dim red]clipboard copy failed[/dim red]")
            console.print()


@cli.command()
@click.option("--limit", "-n", default=20, show_default=True, help="Number of recent entries.")
def log(limit: int) -> None:
    """Show mood commit history."""
    if not LOG_FILE.exists() or not LOG_FILE.read_text(encoding="utf-8").strip():
        console.print()
        console.print("  [yellow]No mood commits yet.[/yellow]")
        console.print("  Run: [bold]mood-commit 焦虑 咖啡 代码[/bold]")
        console.print()
        return

    raw_lines = LOG_FILE.read_text(encoding="utf-8").strip().splitlines()
    entries = [tuple(line.split("\t", 3)) for line in raw_lines if line.count("\t") == 3]
    shown = list(reversed(entries[-limit:]))

    table = Table(
        title=f"[bold]mood commit history[/bold] [dim]({len(shown)} of {len(entries)})[/dim]",
        box=box.ROUNDED,
        header_style="bold magenta",
        show_lines=True,
        padding=(0, 1),
    )
    table.add_column("time",     style="dim",       width=16, no_wrap=True)
    table.add_column("style",                        width=14, no_wrap=True)
    table.add_column("keywords", style="dim cyan",   width=24)
    table.add_column("commit message", style="white", min_width=36)

    for ts, style, kw, msg in shown:
        c = STYLE_COLORS.get(style, "white")
        table.add_row(ts, f"[{c}]{style}[/{c}]", kw.replace(",", "  "), msg)

    console.print()
    console.print(table)
    console.print()


if __name__ == "__main__":
    cli()
