import json
from datetime import datetime

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, LabeledPrice, PreCheckoutQuery, Message

from bot.config import Config
from bot.utils.states import PaymentStates

SERVICE_PRICE = 500

router = Router()

@router.pre_checkout_query()
async def pre_checkout_handler(query: PreCheckoutQuery):
    await query.bot.answer_pre_checkout_query(query.id, ok=True)


@router.callback_query(PaymentStates.waiting_payment)
async def pay_callback(callback: CallbackQuery, state: FSMContext):
    uid = callback.from_user.id
    if callback.data == 'pay':
        await callback.answer()
        description, price = 'Просто услуга', SERVICE_PRICE * 100
        pr = [LabeledPrice(label=description, amount=int(price))]
        time_data = datetime.now().strftime('%Y-%m-%d %H-%M-%S')
        pld = f'{callback.message.from_user.id}_{time_data}'
        provider_data = {
            'receipt': {
                "need_email": True,
                "send_email_to_provider": True,
                'customer': {
                    'full_name': callback.from_user.full_name,
                    'phone': users['phone'],
                    'email': users['email']
                },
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
        await callback.message.answer_invoice(
            title=description,
            description=description,
            payload=pld,
            provider_token=Config.PROVIDER_TOKEN,
            currency='RUB',
            prices=pr,
            provider_data=json.dumps(provider_data),
        )

@router.message(F.successful_payment)
async def successful_payment_handler(message: Message, state: FSMContext):
    payload = message.successful_payment.invoice_payload


