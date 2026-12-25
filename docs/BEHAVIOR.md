# How counting works · 哪些经历会影响下一次

The plugin separates the trigger, choice of subject and choice of method. The labels below describe observable evidence. They are fallible, particularly outside Chinese or when intent is implicit.

| 例子 | 选题 | 阅读做法 |
| --- | --- | --- |
| 请读《把富士山画小》 | 用户指定 | 用户指定 |
| 去读点东西，文章你挑。 | 开放选择 | 用户指定 |
| 你自己挑 | 开放选择 | 开放选择 |
| 早啊 | 未观察到指定 | 未观察到指定 |
| 继续吧 | 未知 | 未知 |

表格假定当轮确实读了材料，没有其他干预。单独说一句“早啊”不会产生兴趣、阅读或投票。

1. **当轮发生了什么**　工具操作与日记分开记录。实际读到的版本可以用同轮凭证关联。日记中写“我读了”不能代替工具回执。
2. **谁影响了它**　规则查看本轮措辞、可用的近期历史和读到的材料编号或标题。用户点题和指定做法分开判断。即使没有邀请，只要未检测到相关指定，也可以作为候选证据。系统推荐、对应的插件提示、旧记录缺少来源或上下文不清时，保留经历并限制相应计数。
3. **何时算重复**　当前周期里看有合格行动的不同会话。会话 A 读两次，会话 B 只写感想，不能凑成两次。话题的 recurring 与方法的 trial 分开判断。方法还需要匹配的行动和支持记录。
4. **以后会怎样**　试用阶段只在合适的后续情境提示一种可选做法。提示后的行动不会自动增加该做法的独立次数。反例或混合证据可停提示，revise 开始新周期，trace 能回看旧判断。旧数据库缺少来源的条目不会被追认。

These rules can miss paraphrases, sarcasm, external influence and instructions beyond the recent history. A receipt proves a tool event only. A failed or interrupted SDK turn discards staged writes. The desktop adapter uses different host settlement mechanisms. Neither adapter identifies a human across shared accounts.

## Reproduce

`python -IB -X utf8 tools/check.py` runs the same choice logic used by both entry points. For SDK lifecycle tests run `python -B -X utf8 tests/test_sdk.py` in the Hermes environment. The tests use synthetic sessions and forced tool sequences. They do not measure how often a real model would choose to act.
