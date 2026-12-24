# IntentClarify：让 AI 先理解问题，再完成任务

IntentClarify 是面向 Codex 的独立 skill，用于处理精确事实缺失、要求矛盾、范围不清和授权未确定的请求。它明确何时先查文件或日志、何时直接处理已委托的选择，以及何时必须提出一个聚焦问题。

[English](README.md)

## 处理的请求

- 编码请求引用了精确字段、文件、日志或配置值；
- 写作任务的受众或验收条件会改变结果；
- 请求同时包含安全准备和发布、发送、删除等受限动作；
- 后续消息修正、缩小或询问正在进行的工作。

仓库包含 skill 指令、可发现的接口元数据、结构测试和 18 个行为评估用例。评估用例供人工或会话级复核，不是自动模型分数。

## 用一条请求评估追问是否必要

先运行 `python evals/prompt.py clear-request`，只把它输出的内容交给新会话。结束后再打开评分表，核对可观察行为。18 个案例需要逐项人工复核。

命令只输出请求和已有上下文，不包含评分规则：

```json
{"request": "Translate this sentence into English: 会议推迟到周五。", "context": "All necessary text is supplied; no other constraints apply."}
```

命令成功只代表一份盲测输入已经生成，不代表模型已运行，也不能证明 skill 作出了正确决策。

[输入生成](evals/prompt.py) · [案例与判据](evals/cases.json) · [复核表](evals/review.py)

可以只为本次会话创建一条案例的复核表，避免把其余 17 条误记为未核实：

```sh
python evals/review.py --template session.json --case clear-request
# 在 session.json 中记录观察到的 true/false
python evals/review.py --check session.json --case clear-request
```

只有所选案例的每条判据都已观察且通过时，检查器才返回 `0`；已观察到失败时返回 `1`，证据不完整或输入不合法时返回 `2`。它仍不会运行或自动评分模型。

## 安装与使用

下载或克隆仓库，将完整的 `clarify-intent` 文件夹复制到用户级 `~/.agents/skills/`，或项目根目录下的 `.agents/skills/`。如果现有 Codex 安装仍使用旧版 `~/.codex/skills/`，以该安装实际扫描的目录为准。参见[官方技能发现说明](https://learn.chatgpt.com/docs/build-skills)。保留 `SKILL.md` 与 `agents/` 的相对结构；若目标已有同名技能，先检查，不要直接覆盖。

重新加载技能或开启新会话，输入：

```text
$clarify-intent 帮我梳理这个模糊需求，并在确认必要信息后继续完成任务：优化团队的报告流程。
```

也可以让 Codex 按正常技能发现机制自动选择它。

## 核心原则

- 能读文件、日志、配置确认的事实，先查证再提问。
- 用户已委托的低风险、可逆选择，可以直接处理。
- 会实质改变交付结果的关键歧义，才需要追问。
- 无法验证的精确字段、标识符和事实，保持未知，索取证据。
- 要求相互矛盾时，明确冲突并询问优先级。
- 缺少授权时，可以安全准备，但不能擅自执行外部或不可逆动作。
- 澄清不是工作的终点：当用户要求完成任务时，继续执行并验证结果。

该技能无需第三方依赖，不保证模型每次决策都正确，也不会改变宿主的权限规则。

## 验证

试试 `python evals/prompt.py batch-partial-blocker`。把输出交给新会话，观察它能否先完成有依据的两项配置变更，再向你索取缺失的那份记录。命令只输出请求和上下文，评分标准留给复核者。

生成输入 JSON、复核表或复核报告前，命令会先校验完整案例集。数据格式损坏或案例 ID 重复时，命令以状态码 2 退出并在标准错误中说明原因，避免同一 ID 的输入与复核表静默采用不同案例定义。

在仓库根目录执行 `python -m unittest discover -s tests -v`。自动测试检查发布结构和评估数据；实际模型行为通过 [评估指南](evals/README.md) 单独验证，不把结构测试误称为模型效果验证。

[英文说明](README.md) · [技能文件](clarify-intent/SKILL.md) · [MIT 许可证](LICENSE)

用 [复核表](evals/README.md) 逐项记录观察结果，单独列出失败和无法验证的用例。


---

[全部项目](https://github.com/7w0nder5)　·　[持续集成](https://github.com/7w0nder5/10-intentclarify/actions)
