from aiogram import Bot
from bot.helpers.date_time import DateAndTimeHelper
from bot.database.repositories.user_repository import UserRepository
from datetime import datetime
from bot.config import Config
from bot.utils.keyboards import Keyboards

from aiogram import types

from bot.services.programm_google import update_user_field_by_username


class EverydayJob:
    @staticmethod
    async def start(bot: Bot):
        """
        Просто пример фоновой задачи
        """
        now = DateAndTimeHelper.get_current_utc_time()

    @staticmethod
    async def check_pod(bot: Bot):
        async with UserRepository() as repo:
            result = await repo.get_user_without_pay(datetime.now())

            if result and len(result) > 0:
                for user in result:

                    await repo.update_status(user.user_id, 'заблокирован')

                    update_user_field_by_username(user.username, 'Статус доступа', 'заблокирован')

                    await bot.restrict_chat_member(chat_id=Config.CHANNEL_ID, user_id=user.user_id, permissions=types.ChatPermissions(can_send_messages=False))
                    await bot.send_message(chat_id=user.user_id, text='Доступ закрыт. Для возобновления оплатите подписку.', reply_markup=Keyboards.inline_payments())


    @staticmethod
    async def send_remember(bot: Bot):
        async with UserRepository() as repo:
            result = await repo.get_user_who_with_pay(datetime.now())
        if result and len(result) > 0:
            for user in result:
                await bot.send_message(chat_id=user.user_id, text=f'Ваша подписка истекает через 5 дней. Продлите доступ', reply_markup=Keyboards.inline_pay_continue())
