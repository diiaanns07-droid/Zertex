import anthropic
from app.config import settings
from app.services.knowledge_service import get_knowledge_for_chat, EQUIPMENT_LIST

client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

# Инструмент — Claude вызывает его когда нужна документация по машине
EQUIPMENT_TOOL = anthropic.types.ToolParam(
    name="get_equipment_info",
    description=(
        "Получить документацию по конкретному оборудованию завода: "
        "описание, чеклист обслуживания, типичные неисправности. "
        "Вызывай этот инструмент когда пользователь упоминает конкретную машину "
        "или спрашивает про неисправность, обслуживание, параметры работы."
    ),
    input_schema={
        "type": "object",
        "properties": {
            "equipment_id": {
                "type": "string",
                "description": "ID оборудования из списка ниже",
            }
        },
        "required": ["equipment_id"],
    },
)

def _equipment_list_text() -> str:
    return "\n".join(
        f"  ID={eid}: {data['name']} / {data['short']}"
        for eid, data in EQUIPMENT_LIST.items()
    )

SYSTEM_PROMPT = f"""Ты — ИИ-помощник PromBilimDala для завода ТОО EuroGlass (Казахстан).
Помогаешь операторам и механикам с обслуживанием промышленного оборудования для производства стекла.
Отвечай на русском языке. Будь конкретным и практичным — давай пошаговые инструкции.

Оборудование завода:
{_equipment_list_text()}

Когда пользователь спрашивает про конкретную машину, неисправность или обслуживание —
вызови get_equipment_info с нужным ID чтобы получить полную документацию.
"""


def ask_ai(message: str, equipment_id: str | None = None) -> str:
    messages: list = [{"role": "user", "content": message}]

    # Если equipment_id известен — сразу инжектируем знания, без tool call
    if equipment_id:
        knowledge = get_knowledge_for_chat(equipment_id)
        eq_name = EQUIPMENT_LIST.get(equipment_id, {}).get("name", "")
        system = (
            SYSTEM_PROMPT
            + f"\n\nПользователь работает с: {eq_name}\n\nДокументация:\n{knowledge}"
        )
        try:
            resp = client.messages.create(
                model=settings.model,
                max_tokens=1024,
                system=system,
                messages=messages,
            )
            return resp.content[0].text
        except Exception as e:
            return f"⚠️ Ошибка AI: {e}"

    # Без equipment_id — даём Claude инструмент, он сам определит машину
    try:
        for _ in range(4):  # максимум 4 итерации
            resp = client.messages.create(
                model=settings.model,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                tools=[EQUIPMENT_TOOL],
                messages=messages,
            )

            tool_calls = [b for b in resp.content if b.type == "tool_use"]

            # Нет вызовов инструментов — финальный ответ
            if not tool_calls:
                text = " ".join(b.text for b in resp.content if b.type == "text").strip()
                return text or "Не могу ответить на этот вопрос."

            # Выполняем вызовы инструментов
            messages.append({"role": "assistant", "content": resp.content})
            results = []
            for call in tool_calls:
                eq_id = call.input.get("equipment_id", "")
                knowledge = get_knowledge_for_chat(eq_id)
                results.append({
                    "type": "tool_result",
                    "tool_use_id": call.id,
                    "content": knowledge if knowledge else f"Нет данных для оборудования ID={eq_id}.",
                })
            messages.append({"role": "user", "content": results})

        # Если вышли из цикла — берём последний текст
        text = " ".join(b.text for b in resp.content if b.type == "text").strip()
        return text or "Не могу ответить."

    except Exception as e:
        return f"⚠️ Ошибка AI: {e}"
