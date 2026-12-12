---
name: spark-atlas
description: "跨学科词卡库：为一个项目从多个学科盲采硬核概念、经典实验和著名失败，建成可复用的词库，再用它审视根本设计、头脑风暴或做成品。用于建火花库、找不到角度审视项目的根本设计、要跨领域的新点子、把陌生概念做进成品。"
---

# Spark Atlas

Agent 在项目里待久了，会被现有设计和用户的措辞锚定。Spark Atlas 从多个学科盲采与项目命题相关的硬核概念，存成这个项目自己的词库；之后每次审视、发散或制作，都从词库取卡，对着项目自己的证据使用。一个项目一个词库，建一次，用很多次。

## 词库

词库在 `~/.local/share/spark-atlas/<项目>/`，下文写作 `<库>`：

- `README.md`：北极星命题、视角列表、领域列表、建库日期、卡数。
- `index.md` 和 `cards/`：一行一卡的索引和全卡，由脚本生成。
- `raw/`：盲采子代理的原始输出。
- `notes.md`：每次用库的记录。

入库、合并、索引、抽卡、查卡都用 `scripts/atlas.py`，用法看 `python3 scripts/atlas.py --help`。

每张卡七栏，格式以 [assets/collector-prompt.md](assets/collector-prompt.md) 为准。卡的价值在后五栏：实验靶点、变量与做法、观测信号与阈值、常见误区、可碰撞。它们把一个名词变成能对着项目执行的检验。卡里的阈值多是大样本下的经验值，标了「待查」的更是，用时只当方向参考。

## 选分支

- `<库>/index.md` 还不存在，或用户要新视角：读 [references/build.md](references/build.md) 建库。用户原本要的是审视、点子或成品时，建完库接着走那个分支。
- 用户想知道根本设计有什么问题，或找不到角度提问：读 [references/audit.md](references/audit.md)。
- 用户要新点子，或想拿陌生的词撞一撞：读 [references/brainstorm.md](references/brainstorm.md)。
- 用户要一个能直接用的东西，比如一段文字、一个方案或一处改动：读 [references/craft.md](references/craft.md)。

用库的三个分支都从同一处开始：读 `<库>/README.md`、`<库>/index.md` 全量和 `<库>/notes.md`。`<库>/notes.md` 记着以前用过的卡和没验证完的事，从那里接着做。

用完在 `<库>/notes.md` 追加一条：日期、用了哪些卡（写卡片 id）、命中或证伪了什么、证据在哪、还有什么待验证。
