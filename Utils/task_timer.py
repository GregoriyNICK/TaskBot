import asyncio
import time

from aiogram.utils.keyboard import InlineKeyboardBuilder

from database import set_task_awaiting_result


task_timers = {}


async def task_timer(bot, task_id, chat_id, deadline):
    try:
        current_time = time.time()
        reminder_time = deadline - 60

        if reminder_time > current_time:
            await asyncio.sleep(reminder_time - current_time)

            await bot.send_message(
                chat_id,
                "Осталась менее одной минуты до окончания времени задачи!"
            )

        current_time = time.time()

        if deadline > current_time:
            await asyncio.sleep(deadline - current_time)

        result = set_task_awaiting_result(task_id)

        if not result:
            return

        buttons = InlineKeyboardBuilder()

        buttons.button(
            text="Да, выполнил",
            callback_data=f"task_result:done:{task_id}"
        )

        buttons.button(
            text="Нет, не успел",
            callback_data=f"task_result:overdue:{task_id}"
        )

        buttons.adjust(2)

        await bot.send_message(
            chat_id,
            "Время выполнения задачи закончилось!\n\n"
            "Ты успел выполнить задачу?",
            reply_markup=buttons.as_markup()
        )

    except asyncio.CancelledError:
        raise

    finally:
        task_timers.pop(task_id, None)


def schedule_task(bot, task_id, chat_id, deadline):
    task_timers[task_id] = asyncio.create_task(
        task_timer(bot, task_id, chat_id, deadline)
    )


def cancel_task_timer(task_id):
    task = task_timers.pop(task_id, None)

    if task and not task.done():
        task.cancel()
