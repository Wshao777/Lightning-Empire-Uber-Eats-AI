import asyncio
from datetime import datetime, timezone

from aiogram import Bot

async def check_bot(name: str, token: str):
    """檢查 Bot Token 及 Telegram API 連線。"""

    result = {
        "name": name,
        "status": "OFFLINE",
        "checked_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "bot_id": None,
        "username": None,
        "error": None,
    }

    if not token:
        result["status"] = "UNCONFIGURED"
        result["error"] = "Token not configured"
        return result

    bot = Bot(token=token)

    try:
        me = await bot.get_me()

        result.update({
            "status": "API_ONLINE",
            "bot_id": me.id,
            "username": me.username,
        })

    except Exception as exc:
        result["error"] = type(exc).__name__

    finally:
        await bot.session.close()

    return result

async def check_all_bots(bot_registry):
    """逐一檢查所有已設定的 Bot。"""

    results = await asyncio.gather(
        *[
            check_bot(name, token)
            for name, token in bot_registry.items()
        ]
    )

    return results

def print_report(results):
    print("\n=== Wshao777 HEALTH REPORT ===")

    for item in results:
        print(
            f"{item['name']}: "
            f"{item['status']} "
            f"@{item['username'] or '-'}"
        )

    online = sum(
        x["status"] == "API_ONLINE"
        for x in results
    )

    print(f"\nAPI Online: {online}/{len(results)}")
