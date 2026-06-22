from app.data.equipment.euroglass import ALL_EQUIPMENT
from app.data.equipment.knowledge_base import SYSTEM_PROMPT_RU

EQUIPMENT_LIST = {
    eq_id: {
        "name": eq["name"],
        "name_kz": eq["name_kz"],
        "short": eq["short"],
        "has_full_docs": eq["has_full_docs"],
    }
    for eq_id, eq in ALL_EQUIPMENT.items()
}

KNOWLEDGE_MAP = {
    eq_id: {
        "desc": eq.get("description"),
        "checklist": eq.get("checklist", []),
        "problems": eq.get("problems"),
    }
    for eq_id, eq in ALL_EQUIPMENT.items()
}


def get_equipment_list() -> list:
    return [
        {
            "id": k,
            "name": v["name"],
            "name_kz": v["name_kz"],
            "short": v["short"],
            "has_full_docs": v["has_full_docs"],
        }
        for k, v in EQUIPMENT_LIST.items()
    ]


def get_equipment_detail(equipment_id: str):
    meta = EQUIPMENT_LIST.get(equipment_id)
    if not meta:
        return None
    knowledge = KNOWLEDGE_MAP.get(equipment_id, {})
    return {
        "id": equipment_id,
        "name": meta["name"],
        "name_kz": meta["name_kz"],
        "short": meta["short"],
        "description": knowledge.get("desc"),
        "checklist": knowledge.get("checklist", []),
    }


def get_knowledge_for_chat(equipment_id) -> str:
    if equipment_id and equipment_id in KNOWLEDGE_MAP:
        data = KNOWLEDGE_MAP[equipment_id]
        parts = []
        if data.get("desc"):
            parts.append(data["desc"])
        if data.get("problems"):
            parts.append(data["problems"])
        if data.get("checklist"):
            checklist_text = "\n".join(
                f"- {'[КРИТИЧНО] ' if item['critical'] else ''}{item['step']}"
                for item in data["checklist"]
            )
            parts.append(f"ЧЕКЛИСТ:\n{checklist_text}")
        return "\n\n".join(parts)

    names = "\n".join(
        f"- ID={k}: {v['name']}" for k, v in EQUIPMENT_LIST.items()
    )
    return f"Список оборудования завода:\n{names}"


def build_system_prompt(equipment_id: str | None) -> str:
    knowledge = get_knowledge_for_chat(equipment_id)
    return SYSTEM_PROMPT_RU.format(knowledge=knowledge)
