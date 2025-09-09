from aiogram import Router, types

from bot.utils.messages import Messages

unknown_router = Router()

@unknown_router.message()
async def unknown_message(message: types.Message):
    """
    Хендлер на любое сообщение, которое не обработано выше
    """

    # Отвечаем пользователю
    await message.answer(Messages.UNKNOWN_COMMAND)

