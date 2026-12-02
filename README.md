<h1 align="center">Minimize Code</h1>

<p align="center"><strong>Less code. Same job.</strong></p>

<p align="center">
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/Agent_Skills-format-2563eb" alt="Agent Skills format"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a" alt="MIT license"></a>
</p>

<p align="center">English · <a href="README.zh-CN.md">简体中文</a></p>

An Agent Skill for Codex that prioritizes less total implementation code while preserving required behavior, correctness, interfaces, and performance constraints.

It can rewrite structure, remove unnecessary layers, consolidate state, and simplify the full affected call chain. It follows the [Agent Skills format](https://agentskills.io/specification). The skill instructions and standalone prompt are written in Chinese.

## Install

The [`skills` CLI](https://github.com/vercel-labs/skills) requires **Node.js 22.20+**. Run this from your target project:

```bash
npx skills add dzrdzrdzr-works/minimize-code --skill minimize-code -a codex
```

Add `-g` to make the skill available across projects:

```bash
npx skills add dzrdzrdzr-works/minimize-code --skill minimize-code -a codex -g
```

| Scope | Skill location |
| --- | --- |
| Current project | `.agents/skills/minimize-code/` |
| Current user (`-g`) | `~/.agents/skills/minimize-code/` |

See the official [CLI options](https://github.com/vercel-labs/skills/blob/main/docs/commands.md) and [Codex skill locations](https://learn.chatgpt.com/docs/build-skills).

## Use

Mention the skill directly in Codex:

```text
$minimize-code Simplify this module and its callers.
Preserve required behavior, interfaces, and performance constraints.
```

For a review without edits, say so explicitly. For a one-off cleanup without installing a skill, copy the complete [Chinese Codex prompt](prompts/codex-cleanup.zh-CN.md) into your project session.

## How it works

Required behavior → full implementation → simpler structure → focused verification → net code change.

- Read project instructions, existing changes, callers, and data flow.
- Compare direct implementations; replace unnecessary architecture where justified.
- Count helpers, callers, state, adapters, and related configuration together.
- Verify the affected behavior and report what changed, what was checked, and the net reduction.

The objective is less code to maintain. A smaller design may require rewriting several files or removing an entire mechanism.

## A small example

Assume `normalize_names` is the only public entry point. It trims each string in a list, keeps order and duplicates, and returns a new list. The factory, mapper object, and callback are internal and have no other supported use.

### Before

```python
def create_mapper(transform):
    def run(values):
        output = []
        for value in values:
            output.append(transform(value))
        return output

    return {"run": run}


def _trim(value):
    return value.strip()


_mapper = create_mapper(_trim)


def normalize_names(names):
    return _mapper["run"](names)
```

### After

```python
def normalize_names(names):
    return [name.strip() for name in names]
```

Factory → mapper object → callback → loop becomes one function → list comprehension.

This example goes from **12 to 2 nonblank implementation lines**, excluding the module docstring. It illustrates a structural simplification; it does not predict savings for other projects.

Run both versions against the example's behavior checks:

```bash
python -m unittest discover -s tests -v
```

## Constraints

- Preserve supported behavior, public contracts, necessary validation, cleanup, and error handling.
- Base removal on actual requirements and call paths. Missing local callers alone do not prove an interface is unused.
- Keep normal formatting, clear names, and useful tests. Count the entire affected implementation consistently.
- Account for evaluation order, side effects, state changes, and required performance before simplifying.
- Report uncertainty and any supported behavior changes. The skill does not claim a globally shortest implementation.

## Files

| File | Purpose |
| --- | --- |
| [SKILL.md](skills/minimize-code/SKILL.md) | Core workflow and constraints |
| [patterns.md](skills/minimize-code/references/patterns.md) | Structural patterns and semantic counterexamples |
| [openai.yaml](skills/minimize-code/agents/openai.yaml) | Codex display metadata and default prompt |
| [codex-cleanup.zh-CN.md](prompts/codex-cleanup.zh-CN.md) | Complete standalone Chinese prompt |
| [before.py](examples/before.py) / [after.py](examples/after.py) | Runnable example implementations |
| [test_examples.py](tests/test_examples.py) | Checks for the example's stated behavior |

## License

[MIT](LICENSE).
