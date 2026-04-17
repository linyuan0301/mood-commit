# mood-commit

Turn your feelings into git commit messages.

```
feat(mood): survived another day powered by anxiety and coffee
PATCH: rain dependency pinned; coding bumped to latest
[MERGED] Today's exhaustion arc, fueled by tea
```

## Install

```bash
pip install click rich
```

Use directly or alias it:

```bash
alias mood-commit="python3 /path/to/mood_commit.py"
```

## Usage

```bash
# Generate from mood keywords (Chinese or English, space-separated)
mood-commit 焦虑 咖啡 代码 下雨
mood-commit anxiety coffee rain debugging

# Pick a specific style
mood-commit 焦虑 咖啡 --style conventional
mood-commit burnout tea --style semver
mood-commit 压力 熬夜 --style pr

# Don't save to log
mood-commit 无聊 冷 --no-save

# Copy to clipboard (macOS)
mood-commit 疲惫 咖啡 --copy

# View history
mood-commit log
mood-commit log -n 5
```

Options (`--style`, `--no-save`, `--copy`) can appear anywhere in the keyword list.

## Template styles

| Style | Example |
|---|---|
| `conventional` | `feat(mood): survived another day powered by anxiety and coffee` |
| `semver` | `HOTFIX: stress overflow — tea applied as emergency workaround` |
| `pr` | `[WIP] Still processing rain, blocked on coding resolution` |

Style is chosen randomly by default.

## Log file

All commits append to `~/.mood_commits.log` (tab-separated).  
`mood-commit log` renders it as a rich table.

## Supported Chinese keywords

焦虑 anxiety · 咖啡 coffee · 代码 coding · 下雨 rain · 开心 joy · 难过 sadness  
疲惫 exhaustion · 压力 stress · 放松 chill · 无聊 boredom · 兴奋 excitement  
茶 tea · 啤酒 beer · 熬夜 late-night · 音乐 music · 读书 reading · 健身 gym  
朋友 friends · 家人 family · 阳光 sunshine · 迷茫 confusion · 截止 deadline  
…and more (unknown words pass through as-is)
