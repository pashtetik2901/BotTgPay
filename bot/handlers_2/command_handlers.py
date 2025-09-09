from aiogram import types, Router
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext

from bot.utils.keyboards import Keyboards
from bot.utils.messages import Messages


command_router = Router()

def register_handlers(dp: Router):
    dp.include_router(command_router)

@command_router.message(CommandStart())
async def start_command(message: types.Message, state: FSMContext):
    await message.answer(Messages.WELCOME_MESSAGE, reply_markup=Keyboards.example_keyboard())


@command_router.message(Command("cancel"))
async def cancel_handler(message: types.Message, state: FSMContext):
    """
    Обработчик команды /cancel.
    Отменяет текущий диалог и очищает состояние FSM.
    """
    current_state = await state.get_state()
    if current_state is None:
        return

    # Очищаем состояние
    await state.clear()
    await message.answer("Диалог отменён.")    
