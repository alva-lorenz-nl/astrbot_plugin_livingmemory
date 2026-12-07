"""与 astrbot_plugin_card_studio（角色卡积木工坊）的无侵入软桥接。

当角色卡积木工坊未安装、未启用或当前对话线未绑定托管卡时，全部安全回退为 False，
不影响 LivingMemory 原有的任何默认行为与历史数据。
"""

from __future__ import annotations

from typing import Any

RP_TIMELINE_DATE_PLACEHOLDER = (
    "（独立架空剧情时间线：请勿推断或写入现实公历日期，仅按剧情先后记录事件）"
)


def _find_card_studio_plugin(context: Any) -> Any | None:
    if context is None:
        return None
    get_stars = getattr(context, "get_all_stars", None)
    if not callable(get_stars):
        return None
    try:
        for meta in get_stars() or []:
            name = str(getattr(meta, "name", "") or "")
            inst = getattr(meta, "star_cls", None) or getattr(meta, "instance", None)
            if not inst:
                continue
            cls_name = inst.__class__.__name__
            if name == "astrbot_plugin_card_studio" or cls_name == "CardStudioPlugin":
                if hasattr(inst, "service"):
                    return inst
    except Exception:
        return None
    return None


def is_realtime_disabled_by_card_studio(
    context: Any,
    session_id: str | None,
    conversation_id: str | None = None,
) -> bool:
    """判断当前对话线是否在角色卡积木工坊中关闭了现实时间感知（如沉浸剧情 RP 模式）。

    Returns:
        True: 仅当工坊已安装、该对话线绑定了托管角色卡，且其聊天模式明确关闭了 inject_real_time。
        False: 未安装工坊 / 未绑定托管卡 / 日常陪伴模式（保持 LivingMemory 原生行为）。
    """
    if not session_id and not conversation_id:
        return False
    plugin = _find_card_studio_plugin(context)
    if plugin is None:
        return False
    service = getattr(plugin, "service", None)
    if service is None:
        return False

    try:
        resolved = None
        if hasattr(service, "resolve_compiled_card"):
            resolved = service.resolve_compiled_card(
                umo=str(session_id or ""),
                conversation_id=str(conversation_id) if conversation_id else None,
            )
        elif hasattr(service, "resolve_binding_info"):
            resolved = service.resolve_binding_info(
                umo=str(session_id or ""),
                conversation_id=str(conversation_id) if conversation_id else None,
            )
        if not resolved or not isinstance(resolved, dict):
            return False
        prefs = resolved.get("prefs")
        if not isinstance(prefs, dict):
            return False
        return prefs.get("inject_real_time") is False
    except Exception:
        return False


def conversation_profile_scope(
    memory_scope: str | None,
    conversation_id: str | None,
) -> str:
    """将用户档案作用域按对话线 (conversation_id) 隔离，替代原人格级别隔离。"""
    base = str(memory_scope or "").strip()
    cid = str(conversation_id or "").strip()
    if base and cid:
        return f"{base}::conv:{cid}"
    return base


def split_profile_scope(scope: str | None) -> tuple[str, str]:
    """拆分用户档案作用域为 (base_scope, conversation_id)。

    对于按对话线隔离的新格式 ``<base>::conv:<cid>`` 返回 ``(base, cid)``；
    对于旧格式无 ``::conv:`` 后缀的作用域返回 ``(scope, "")``。
    """
    raw = str(scope or "").strip()
    marker = "::conv:"
    if marker in raw:
        base, cid = raw.split(marker, 1)
        return base.strip(), cid.strip()
    return raw, ""
