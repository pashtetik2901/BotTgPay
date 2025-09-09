from aiogram import types, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.filters.chat_member_updated import ChatMemberUpdatedFilter, MEMBER, IS_MEMBER, IS_NOT_MEMBER
from aiogram.fsm.context import FSMContext

from aiogram.enums.chat_member_status import ChatMemberStatus

from bot.utils.keyboards import Keyboards
from bot.utils.messages import Messages

from bot.database.repositories.dispatchers_repository import DispatcherRepository

from bot.config import Config
from bot.services.programm_google import add_row

from bot.database.repositories.user_repository import *


router_enter = Router()

def register_handlers(dp: Router):
    dp.include_router(router_enter)


@router_enter.chat_join_request()
async def enter_user(update: types.ChatJoinRequest):
    user_id = update.from_user.id
    await update.approve()
    
    from main import bot
    await bot.restrict_chat_member(chat_id=Config.CHANNEL_ID, user_id=user_id, permissions=types.ChatPermissions(can_send_messages=False))



# @router_enter.my_chat_member(ChatMemberUpdatedFilter(member_status_changed=(ChatMemberStatus.LEFT, ChatMemberStatus.MEMBER)))
# async def hello_message_group(event: types.ChatMemberUpdated):
#     user = event.new_chat_member.user
#     chat_id = event.chat.id
#     user_id = user.id
#     username = user.username

#     await bot.restrict_chat_member(chat_id=Config.CHANNEL_ID, user_id=user_id, permissions=types.ChatPermissions(can_send_messages=False))


#     add_row(
#         username,
#         'заблокирован',
#         "пользователь",
#         user_id
#     )

#     from main import bot
#     await bot.send_message(chat_id=chat_id, text=f'Привет {event.from_user.full_name}, чтобы получить доступ к сообщениям тебе нужно оплатить подписку, для этого перейди в бот {Config.LINK_BOT}')

# @router_enter.my_chat_member(ChatMemberUpdatedFilter(IS_NOT_MEMBER >> IS_MEMBER))
# async def on_chat_member_update(event: types.ChatMemberUpdated):
#     print('okey')




@router_enter.message(F.content_type == types.ContentType.NEW_CHAT_MEMBERS)
async def new_members_handler(message: types.Message):
    chat_id = message.chat.id
    for new_member in message.new_chat_members:
        from main import bot

        async with DispatcherRepository() as db:
            result = await db.get_dispatcher(new_member.username)

        if result == False:

            add_row(
                new_member.username,
                'заблокирован',
                "пользователь",
                new_member.id
            )

            await bot.restrict_chat_member(chat_id=chat_id, user_id=new_member.id, permissions=types.ChatPermissions(can_send_messages=False))
            print(f'ID - {chat_id}')
            await message.answer(text=f'Привет {new_member.full_name}, чтобы получить доступ к сообщениям тебе нужно оплатить подписку, для этого перейди в бот {Config.LINK_BOT}')

