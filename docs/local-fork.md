# 本地改版说明（alva-lorenz-nl fork）

本目录不是上游原版，而是在上游 `lxfight/astrbot_plugin_livingmemory` 基础上做的**对话线隔离改版**。
上游原版仓库：<https://github.com/lxfight-s-Astrbot-Plugins/astrbot_plugin_livingmemory>
本改版仓库：<https://github.com/alva-lorenz-nl/astrbot_plugin_livingmemory>

## 一、安装源怎么走

- 插件市场/插件列表里显示的源（`plugin_install_sources` 记录）已改为 `install_method: repository`，
  `repo` 指向本改版仓库，`download_url` 置空。
- 也就是说 WebUI 里点「更新」时，AstrBot 走的是仓库安装通道，拉的是本改版仓库，不会回落到上游原版。
- `metadata.yaml` 的 `repo` 字段同样指向本改版仓库，两处必须保持一致；
  若只改其中一处，WebUI 会出现「来源不一致」提示，更新按钮可能失效。

## 二、更新前必须知道的几件事

1. **更新会覆盖插件目录里的代码文件**，所以任何本地改动都必须先提交进本改版仓库，否则下一次一键更新就丢了。
2. **不会被动到的部分**：`living_memory.db`、`living_memory.index`、`storage/`、`data/config/astrbot_plugin_livingmemory_config.json`。
   但升级前仍建议先备份数据库，尤其是跨越配置结构变更的版本（2.13 → 2.15 有 schema 与默认值调整）。
3. 如果某次更新后插件加载失败，先把 `data/plugins/astrbot_plugin_livingmemory` 整个目录回滚到备份，
   再检查 `requirements.txt` 是否有新依赖没装。
4. 上游每次发版都可能改动内部模块路径（如 2.15 新增 `core/utils/memory_visibility.py`、
   `core/prompts/private_memory_injection_notice.txt`），本改版的隔离逻辑依赖这些位置，合并时要逐文件比对。

## 三、对话线隔离相关的注意点

- 记忆的读写、召回、反思存储都必须带 `conversation_id`（会话唯一标识，形如 `平台:消息类型:会话ID`）。
- **缓存 key 必须带 `conversation_id`**：早期版本只按 `persona_id` 做缓存键，导致不同对话线的记忆互相串味。
  凡新增缓存（召回结果、画像、注入提示词等）都要把 `conversation_id` 纳入 key。
- 检索侧：`memory_search` / `memory_agentic_search` / WebUI 搜索都要支持按 `conversation_id` 过滤；
  不传时保持原有全局行为，避免老配置失效。
- 数据库里历史记忆若无 `conversation_id`，按「全局记忆」处理，不要直接丢弃。

## 四、升级到上游 2.15.0 时的适配清单

| 位置 | 上游 2.15.0 的变化 | 本改版要做的事 |
| --- | --- | --- |
| `core/utils/memory_visibility.py` | 新增可见性判定 | 隔离判定改为走这里，避免两套逻辑并存 |
| `core/prompts/private_memory_injection_notice.txt` | 新增注入提示 | 注入时带上对话线上下文，勿硬编码 |
| `core/managers/memory_engine_*.py` | 召回/写入参数调整 | 把 `conversation_id` 透传到新增参数位 |
| `pages/dashboard/*` | 前端资源有 `settings.min.js` 等新增 | 前端改动需重新 `npm run build`（`scripts/build_dashboard.mjs`） |
| `tests/` | 新增 `tests/eval`、`fixtures` | 保留本地隔离用例，合并上游新用例 |

## 五、改版新增能力（相对上游）

- 记忆列表与详情显示 `conversation_id`。
- 搜索支持按 `conversation_id` 精确/模糊过滤。
- 召回缓存按对话线隔离，避免跨会话污染。

> 维护提示：本文件与 `README.md` 顶部的「本地改版」提示、`CHANGELOG.md` 的 Local 段应同步更新。
