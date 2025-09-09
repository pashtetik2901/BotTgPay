from aiogram import types, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, LabeledPrice

from bot.utils.keyboards import Keyboards
from bot.utils.messages import Messages

from bot.database.repositories.user_repository import *

from bot.config import Config
from bot.utils.state import AdminState
from bot.services.programm_google import add_row
from bot.database.repositories.dispatchers_repository import DispatcherRepository
import json

from datetime import datetime


router_admin = Router()

def register_handlers(dp: Router):
    dp.include_router(router_admin)

@router_admin.message(Command('admin'))
async def enter_admin(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    enter = False
    for item in Config.ADMIN_IDS:
        if user_id == item:
            enter = True
            break
    
    if not(enter):
        await message.answer(text='Вы не администратор')
    else:
        await message.answer(text='Вы вошли в панель администратора', reply_markup=Keyboards.admin_menu())
        await state.set_state(AdminState.admin)

@router_admin.message(F.text == "Добавление диспетчеров", AdminState.admin)
async def add_dispatcher(message: types.Message, state: FSMContext):
    await message.answer(text='Введите username пользователя, в формате @...')
    await state.set_state(AdminState.wait_username_add)

@router_admin.message(F.text == "Удаление диспетчеров", AdminState.admin)
async def delete_dispatcher(message: types.Message, state: FSMContext):
    await message.answer(text='Введите username пользователя, в формате @...')
    await state.set_state(AdminState.wait_username_del)

@router_admin.message(AdminState.wait_username_add)
async def gave_username(message: types.Message, state: FSMContext):
    username = message.text

    async with DispatcherRepository() as db:
        await db.add_disp(username)

    add_row(
        username,
        'Бессрочно',
        "Бессрочно",
        "активен",
        "Диспетчер"
    )

    await message.answer(text=f'Вы добавили нового диспетчера {username}, теперь поделитесь с ним ссылкой на канал - {Config.LINK_CHANNEL}', reply_markup=Keyboards.admin_menu())
    await state.set_state(AdminState.admin)

@router_admin.message(AdminState.wait_username_del)
async def gave_username(message: types.Message, state: FSMContext):
    username = message.text

    async with DispatcherRepository() as db:
        await db.delete_disp(username)

    await message.answer(text=f'Вы удалили диспетчера {username}', reply_markup=Keyboards.admin_menu())
    await state.set_state(AdminState.admin)