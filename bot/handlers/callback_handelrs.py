from aiogram import types, Router, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, LabeledPrice

from bot.utils.keyboards import Keyboards
from bot.utils.messages import Messages

from bot.database.repositories.user_repository import *

from bot.handlers.start_handlers import start_command

from bot.config import Config
import json

from datetime import datetime


router_callback = Router()

def register_handlers(dp: Router):
    dp.include_router(router_callback)

def check(chat_member: types.ChatMember) -> bool:
    return chat_member.status not in ['left', 'kicked']

# @router_callback.callback_query(F.data.startswith('argee_rule'))
# async def agree_rule(callback: CallbackQuery):
#     await callback.message.answer(text='✅ Вы успешно приняли правила', reply_markup=Keyboards.inline_subscribe())
#     #await callback.message.answer(text='Чтобы оплатить подписку введите команду /subscribe')

@router_callback.callback_query(F.data.startswith('pay_inl'))
async def pay_message_callback(callback: CallbackQuery, state: FSMContext):
    try:

        await callback.answer()
        uid = callback.from_user.id
        username = callback.from_user.username

        from main import bot

        chat_member = await bot.get_chat_member(chat_id=Config.CHANNEL_ID, user_id=uid)

        if check(chat_member):    

            # async with UserRepository() as db:
            #     user: User = await db.get_by_telegram_id(uid)

            # if user:
            user = UserBase(user_id=uid, username=username)

            async with UserRepository() as db:
                result = await db.add_user(user)

            SERVICE_PRICE = 350

            name, price = "Подписка на телеграм канал", SERVICE_PRICE * 100
            description = "Оплата подписки для доступа в телеграм канал"
                


            pr = [LabeledPrice(label=name, amount=int(price))]
            time_data = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
            pld = f'{callback.from_user.id}_{time_data}'
            provider_data = {
                'receipt': {
                    "need_email": True,
                    "send_email_to_provider": True,
                    # 'customer': {
                    #     'full_name': callback.from_user.full_name,
                    #     'phone': user.number,
                    #     'email': user.email
                    # },
                    'items': [
                        {
                            'description': description,
                            'quantity': 1,
                            'amount': {
                                'value': SERVICE_PRICE,
                                'currency': 'RUB'
                            },
                            "vat_code": 1,
                            "payment_mode": "full_payment",
                            "payment_subject": "service"
                        }
                    ],
                    "tax_system_code": 1
                }
            }
            print(f"Price: {price}, Provider Data Amount: {SERVICE_PRICE}")
        
            await callback.message.answer_invoice(
                title=name,
                description=description,
                payload=pld,
                provider_token=Config.PROVIDER_TOKEN,
                currency='RUB',
                prices=pr,
                provider_data=json.dumps(provider_data),
                need_email=True,
                need_phone_number=True,
                send_email_to_provider=True,
                send_phone_number_to_provider=True
            )

        else:
            await callback.message.answer(text=f'Вы не подписаны на канал: {Config.LINK_CHANNEL}')
            await start_command(callback.message, state)

    except Exception as err:
        await callback.message.answer(text=f'Error-{err}')
