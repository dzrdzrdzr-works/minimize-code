<h1 align="center">Minimize Code</h1>

<p align="center"><strong>Less code. Same job.</strong></p>

<p align="center">
  <a href="https://agentskills.io/specification"><img src="https://img.shields.io/badge/Agent_Skills-format-2563eb" alt="Agent Skills 格式"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-16a34a" alt="MIT 许可证"></a>
</p>

<p align="center"><a href="README.md">English</a> · 简体中文</p>

面向 Codex 的 Agent Skill：在满足实际功能、正确性、必要接口与明确性能约束的前提下，以减少整个相关实现的总代码量为主要目标。

允许重写结构、删除多余层次、合并状态，并沿完整调用链精简实现。遵循 [Agent Skills 格式](https://agentskills.io/specification)。技能指令与独立提示词均使用中文。

## 安装

[`skills` CLI](https://github.com/vercel-labs/skills) 需要 **Node.js 22.20+**。在目标项目目录中执行：

```bash
npx skills add dzrdzrdzr-works/minimize-code --skill minimize-code -a codex
```

加上 `-g`，即可在当前用户的不同项目中使用：

```bash
npx skills add dzrdzrdzr-works/minimize-code --skill minimize-code -a codex -g
```

| 范围 | 技能位置 |
| --- | --- |
| 当前项目 | `.agents/skills/minimize-code/` |
| 当前用户（`-g`） | `~/.agents/skills/minimize-code/` |

参数与路径见官方 [CLI 文档](https://github.com/vercel-labs/skills/blob/main/docs/commands.md)和 [Codex 技能文档](https://learn.chatgpt.com/docs/build-skills)。

## 使用

在 Codex 中直接调用：

```text
$minimize-code 精简这个模块及其相关调用链。
保留实际功能、必要接口和明确的性能约束。
```

如果只想审查而不修改代码，请明确说明。无需预装技能的一次性清理，可直接复制完整的 [Codex 中文提示词](prompts/codex-cleanup.zh-CN.md)，粘贴到对应项目的会话中。

## 工作方式

确认必需行为 → 阅读完整相关实现 → 替换多余结构 → 必要验证 → 统计净变化。

- 阅读项目指令、已有修改、调用方与数据流。
- 比较更直接的实现，有依据时重写现有架构。
- 将辅助函数、调用方、状态、适配层和相关配置一并计入。
- 验证受影响行为，说明主要删改、实际检查与代码净减少量。

目标是减少需要维护的实现。更小的设计可能需要同时重写多个文件，或整体移除一套不再必要的机制。

## 一个小例子

假设 `normalize_names` 是唯一公开入口：对字符串列表逐项去除首尾空白，保持顺序与重复项，并返回新列表。工厂、映射对象和回调均为内部实现，没有其他受支持用途。

### 精简前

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

### 精简后

```python
def normalize_names(names):
    return [name.strip() for name in names]
```

工厂 → 映射对象 → 回调 → 循环，简化为一个函数 → 列表推导式。

本例的非空实现行从 **12 行减少到 2 行**，不计模块文档字符串。这只是结构简化的小示例，不能据此推算其他项目的收益。

对两个版本运行示例行为检查：

```bash
python -m unittest discover -s tests -v
```

## 约束

- 保留受支持行为、公开契约，以及必要的验证、资源清理和错误处理。
- 根据真实需求与调用路径删改；仅仅找不到本地调用，不足以证明接口无用。
- 保持正常格式、清楚命名和有效测试，对整个受影响实现使用一致的统计口径。
- 简化前核实求值顺序、副作用、状态变化与必要性能要求。
- 如实说明不确定项和受支持行为的变化，不承诺达到全局最短实现。

## 文件

| 文件 | 用途 |
| --- | --- |
| [SKILL.md](skills/minimize-code/SKILL.md) | 核心工作流程与约束 |
| [patterns.md](skills/minimize-code/references/patterns.md) | 结构简化模式与语义反例 |
| [openai.yaml](skills/minimize-code/agents/openai.yaml) | Codex 显示信息与默认提示词 |
| [codex-cleanup.zh-CN.md](prompts/codex-cleanup.zh-CN.md) | 完整的独立中文提示词 |
| [before.py](examples/before.py) / [after.py](examples/after.py) | 可运行的前后实现 |
| [test_examples.py](tests/test_examples.py) | 检查示例约定的行为 |

## 许可

[MIT](LICENSE)。
