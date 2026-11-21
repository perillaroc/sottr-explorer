# 全收集图鉴（schema 2.1.0）

`collectibles_catalog.json`：按“全收集（成就/100% 完成度）”口径整理的收集品图鉴，
也是界面「区域与收集」与 CLI `plan` 的数据源。

事实来源、对账与门禁决策见 `docs/data/research/findings.md`、`docs/data/research/reconciliation.md`、
`docs/data/research/derived-tables.md` 与 `../metadata/README.md`。

## 结构

| 字段 | 说明 |
| --- | --- |
| `totals` | 条目 470（故事 302 + 非故事 168）、必收 352、DLC 42、带位置 409、已确定区域 470 |
| `acquisition_rules` | 获取方式规则表（`key → {text_zh, text_en, source, limitations}`）；**人工整理**，标 `curated` |
| `categories` | 类别清单：必收（artifacts 295、monoliths 12、survival_caches 77、crypt_treasures 10）、可选（explorer_backpacks 15、archivist_maps 19、strongboxes 8、crypt_entrances 9、gym_training 8、test_items 2、croft_manor_extra 7）、`challenge_tombs` 为 `null`（未闭合）。每个类别带 `acquisition_rule_key`；`artifacts` 与 `croft_manor_extra` 另有 `subcategories`（relics/documents/murals，各带自己的规则键） |
| `collections` | 42 个故事合集（35 基础 + 7 DLC；`Prologue` 组 7 条不要求）；含 `display_zh` / `display_en` 的条目可显示人工整理的合集名 |
| `units` | 子关卡命名：`unit_id → {zone, display_en, display_zh, name_source, region_slug}`（65 条） |
| `regions` | 26 个游戏区域 + 特殊区域；每条带 `slug` / `name_en` / `name_zh` / `item_count` / `binding`（签名匹配证据）与挑战古墓、营地、挑战、任务目标列表（`missions` 语义未定，不用于缺失） |
| `items` | 每条：内部候选名 `name`、游戏中英名 `name_en`/`name_zh`、类别、子类别、`region_hash`/`region_slug`、`unit`、`position`（关卡内相对位置，**未校准**）、`is_dlc`、必收标记、`acquisition_note`（中文注记）、`acquisition_note_en`（英文注记）、`acquisition_note_scope`（`item` / `collection` / `unit`）、`acquisition_note_source`（`curated` / `game_data`）；共用 ID 见 `shared_id`/`shared_names` |

名称口径：故事条目使用游戏官方名；非故事条目没有官方名称，计划与界面使用
“类别 · 区域 · 子关卡 · 序号”的位置式回退名，内部候选名只保留在 `internal_name`
字段与详情/诊断中。

## 可选类别与 DLC

**可选类别与 DLC 仅展示。** 它们都不进入必收 352，也不参与个人完成度。

| 可选类别 | 条目 | 参考状态 | 依据 |
| --- | --- | --- | --- |
| `strongboxes` 保险箱 | 8 | **已验证** | 存档区域计数器 `Strongboxes`（5 个区域，合计 8）；`validate_region_counters.py` 通过 |
| `explorer_backpacks` 探险者背包 | 15 | **已验证** | 两个 100% 参考存档均观察到 15/15 |
| `archivist_maps` 档案图 | 19 | **已验证** | 两个 100% 参考存档均观察到 19/19 |
| `crypt_entrances` 墓穴入口 | 9 | **已验证** | 两个 100% 参考存档均观察到 9/9（区域计数器 `Crypts` 对应的是墓穴宝藏 10 条，不是入口） |
| `gym_training` / `test_items` / `croft_manor_extra` | 8 / 2 / 7 | 不适用 | 训练场、测试项与庄园额外记录，不计入收集品 |

“两个 100% 参考存档”指 `data/metadata/reference_sets.json` 的 `source_save_hashes`
所对应的 Medium 无 DLC 与 NG+ 全 DLC 存档。界面（`FullCollectionPage`）只对
**已验证** 的类别显示 `已收/总数`，依据可以是存档区域计数器或 100% 参考存档；
其余可选类别只显示已观察数并标「参考数未知」，不把目录条目数当分母。实现表见
`apps/desktop/src/data/optional-references.ts`。

**DLC 故事条目**：42 条，按 7 个合集（`DLC01_COLLECT_STORY`–`DLC07_COLLECT_STORY`）分组，
总数 42 由 NG+ 全 DLC 100% 参考存档观察到 42/42 验证。在全收集页显示每组已收/总数与
进度条，并明确标「不计入 100%」；不进入必收 352 或全收集结论。
公开的 DLC 包名未在数据中核实，界面用 `DLC01`–`DLC07` 中性标签。

### 参考证据

`optional_reference_evidence.json` 固定两个 100% 参考存档观察到的完整 ID 集：
探险者背包 15、档案图 19、墓穴入口 9，以及 NG+ 全 DLC 存档的 42 条 DLC（按 7 个合集）。
文件同时记录两份存档的 SHA-256，且必须与 `data/metadata/reference_sets.json` 的
`source_save_hashes` 一致；`optional_references.py check` 校验来源哈希、ID 集、类别归属
与图鉴计数，CI 只读已提交文件即可运行。

```powershell
py -3 data/catalog/optional_references.py check        # CI：证据与图鉴一致
py -3 data/catalog/optional_references.py capture `
    <medium-analysis.json> <medium-save1.dat> `
    <ngplus-analysis.json> <ngplus-save1.dat>          # 开发期：从 100% 存档重新生成
```

`capture` 需要 `sottr-cli analyze` 的输出与仓库外的 100% 参考存档；它验证分析结果为
`save1.dat`、整体 100% 且物品表完整，再写入证据文件。

## 生成与校验

```powershell
# 需要仓库外的提取物（见 docs/data/research/extraction.md 与 docs/data/research/derived-tables.md）：
py -3 research/game-data/build_derived_tables.py <work_dir> <trreboot_tools_dir>
py -3 data/catalog/build_catalog.py <work_dir>          # 写入/更新
py -3 data/catalog/build_catalog.py <work_dir> --check  # 校验与现有文件一致
```

自检（生成器内置）：故事 302、非故事 168、故事必收 253、全部条目有区域、
302 条故事条目有官方中文名、全部 unit 有 zone 名；另有指引覆盖
`352 必收 / 243 地图 / 32 合集 / 77 子关卡 / 0 未覆盖`。输出同时通过
`schemas/catalog.schema.json` 契约（`pnpm contract:validate`）。

## 指引覆盖（v0.2.0）

`guidance.json` 与 `guidance.py` 在构建时给必收条目补文字指引：

- 32 条无坐标条目（集中在支线/挑战古墓奖励）→ 合集注记；
- 77 条有坐标但所属 unit 无底图的条目 → 子关卡注记；
- 其余 243 条有坐标且 unit 有底图 → 地图。

不变量：每条 `required_for_100` 必须满足
`(position && unit 有底图) || acquisition_note`。构建自检固定为
`352 / 243 / 32 / 77 / 0`；CI 另跑：

```powershell
py -3 data/catalog/check_guidance.py
py -3 data/catalog/optional_references.py check
```

该检查只读已提交数据，不需要仓库外提取物；目录与 `guidance.json` 不一致、
注记缺失或覆盖下降都会失败。注记为项目原创整理，基于图鉴的合集/区域/子关卡与
坐标数据推断，未逐条与游戏内核实，不复制第三方攻略原文。

## 逐条攻略映射

`guides.json` 是逐条攻略映射的**创作数据集**：按图鉴条目 ID 记录来源、来源页内的
定位（页码/分 P/段落）、粒度与核对状态。构建时 `data/metadata/build_metadata.py`
读取它，只有 `scope = "item"` 且 `confidence = "verified"` 的引用会合并为元数据
`exact_guide_item` 定位，最终出现在报告 `locations` 与详情直链；`inferred` /
`coverage_only` 只保留在创作记录中，不进入产品。

```powershell
py -3 data/catalog/check_guides.py              # 结构、来源与覆盖计数
py -3 data/catalog/check_guides.py --worklist   # 打印仍缺逐条链接的必收条目
py -3 data/catalog/check_guides.py --worklist --text-only  # 只看无地图的必收条目（当前 0 条待补）
py -3 data/catalog/check_guides.py --dlc-worklist  # 打印仍缺逐条链接的 DLC 条目
```

当前：**387 条** verified item 映射——352 条覆盖全部必收条目（352/352），
35 条覆盖 DLC 条目。DLC 1、2、3、6、7 已全部覆盖；DLC 4/5 仍有 7 条待补：
Cypher Wheel Position 1–3、Hidden Clue、Source of the Food、Trial Reward、
Decoded Message。现有可访问来源未给出这些条目的逐条位置。
每条必收都有地图、合集/子关卡指引或逐条攻略来源；
`check_guides.py` 的期望计数需随批次显式更新，不允许静默漂移。

### DLC 待补工作清单

| 条目 | ID | 来源现状 |
| --- | --- | --- |
| Cypher Wheel Position 1 | `0xBA280E1C` | Fandom / Virtual Lara 只有物品描述，无取得位置 |
| Cypher Wheel Position 2 | `0xCDC2FAF3` | 同上 |
| Cypher Wheel Position 3 | `0x01F16D6E` | 同上 |
| Hidden Clue | `0x696CD437` | Virtual Lara 写“与 Sayri 的尸体一同下葬”，无可执行位置 |
| Source of the Food | `0x5B10D527` | 只有物品描述，无取得位置 |
| Trial Reward | `0xA687997B` | 只有物品描述，无取得位置 |
| Decoded Message | `0xB869D6C6` | 只有物品描述，无取得位置 |

`py -3 data/catalog/check_guides.py --dlc-worklist` 可直接打印上述 ID、合集与区域。
已排查但不可用的来源：GameFAQs Collectible Maps 与 TrueAchievements（Cloudflare 拦截，
Wayback 无副本）、YouTube 字幕与 Invidious/Piped 镜像（不可达）。后续需要可访问的
图文/视频攻略，或人工核对后再写入；在此之前不生成推断记录。

## 验收（最强的一条）

```powershell
py -3 research/game-data/validate_region_counters.py `
    data/catalog/collectibles_catalog.json <work_dir>/cli_analyze/analysis.json save1.dat
```

把图鉴的「区域 × 子类别」总数与已收集数，与**存档自带的区域计数器**
逐行对账：**43/43 行完全吻合**（另 2 行属克劳馥庄园，该区域没有计数器）。
这条同时验证区域绑定、子类别推导、DLC 排除、非故事类别映射与状态判定。

## 核心与 CLI

- 加载：`sottr_core::catalog::Catalog::from_json`（严格模式：拒绝未知字段、
  稳定错误码、校验区域 slug、坐标范围、获取规则引用与各项计数）。
- 按区域计划：`sottr_core::atlas::plan`（纯函数：图鉴 + 观察集合 → 区域/类别逐项状态、
  子关卡、相对位置与获取方式）。前端 `src/data/atlas.ts` 是它的镜像实现，
  由 `tests/atlas-plan.spec.ts` 以 CLI 黄金输出逐字段对照。

```powershell
sottr-cli analyze --input <存档目录> --context campaign --output <分析目录> --metadata data/metadata
sottr-cli plan --catalog data/catalog/collectibles_catalog.json `
    --analysis <分析目录>/analysis.json --output <新目录> [--input save1.dat]
sottr-cli missing --catalog data/catalog/collectibles_catalog.json `
    --analysis <分析目录>/analysis.json --output <新目录> [--input save1.dat]
```

`plan` 输出 `plan.json`：每个区域的收集品清单、已收集/未收集、所属子关卡、
关卡内相对位置（未校准）与获取方式/指引；特殊区域单独成组，不计入主区域合计。
`missing` 仍按类别回答「100% 必收还差哪些」（规则与 T22 一致，未改动）。

## 已知未闭合项（按 T22 不进入缺失结论）

1. **挑战古墓 ID 共用**：12 个古墓名共享 8 个唯一 ID，其中 5 个名共用占位 ID
   `0xC9D62DEE`（Pillars/Gift/Gate/Xolotl/Fire_Mountain），gym 中 2 个名共用
   `0x98564B9D`；按 ID 无法逐项判定，类别整体标记 `null`。界面按名称列出，
   但“缺失”只按共用 ID 观察，不拆分假点。
2. **任务目标（missions）**：20 条与外部「8 条支线」不符，语义未定，不展示为缺失。
3. **坐标未校准**：只作关卡内相对位置；只有所属 unit 有底图时才画地图，
   其余显示散点并配合集/子关卡文字指引。
4. **获取方式**：`acquisition_rules` 是人工整理的类别通用说明；
   `items[].acquisition_note` 已为无坐标/无底图的必收条目补合集或子关卡指引，
   具体触发点仍未逐条与游戏内核实。
5. **三个特殊区域**（`_challenge_tombs` / `_special` / `croft_manor`）无存档区域计数器，
   单独成组，不参与主区域进度。

## 许可与门禁

产品代码采用 MIT（根目录 `LICENSE`），**不覆盖本图鉴等游戏数据事实**。图鉴中的
名称、区域、坐标与计数是《古墓丽影：暗影》的数据事实；项目所有者已确认
（2026-10-17）可随交付版发布，该确认与 SSOTR 计数事实的定性（2026-10-31）都记录在
`THIRD_PARTY_NOTICES.md` 第 3、6 节。

名称来源 TrRebootModTools `tr11collectibles.bt`、zone 来源 `tr11zones.bt`（均 MIT，
全文见 `licenses/TrRebootModTools-MIT.txt`）；中英名来自游戏 `locals.bin` 的表内对齐
（见 `docs/data/research/derived-tables.md`）。

合集/子关卡指引（`guidance.json` 与 `items[].acquisition_note*`）是项目原创整理文字，
不含第三方攻略原文，不改变上述数据事实的许可边界。
