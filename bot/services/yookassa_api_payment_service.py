import uuid

from yookassa import Configuration, Payment
from datetime import datetime

from bot.config import Config


class PaymentService:
    def __init__(self):
        """
        Инициализация сервиса платежей.
        :param shop_id: ID магазина из личного кабинета ЮKassa.
        :param secret_key: Секретный ключ из личного кабинета ЮKassa.
        """
        Configuration.account_id = Config.YOOKASSA_CLIENT_ID
        Configuration.secret_key = Config.YOOKASSA_CLIENT_SECRET

    def create_payment(self, user_id: int, phone: str, amount: float, description: str) -> dict:
        """
        Создание платежа через ЮKassa.
        :param user_id: ID пользователя в Telegram.
        :param amount: Сумма платежа.
        :param description: Описание платежа.
        :param phone: Телефон пользователя (требуется для чека).
        :return: Словарь с данными о созданном платеже.
        """
        idempotence_key = str(uuid.uuid4())
        payment = Payment.create({
            "amount": {
                "value": f"{amount:.2f}",
                "currency": "RUB"
            },
            "confirmation": {
                "type": "redirect",
                "return_url": "https://example.com/success"  # Можно использовать временный URL
            },
            "capture": True,
            "description": description,
            "receipt": {  # Добавляем информацию о чеке
                "customer": {
                    "phone": phone,  # Телефон пользователя
                    # "email": None  # Email можно не указывать
                },
                "items": [
                    {
                        "description": description,  # Описание товара/услуги
                        "quantity": "1.00",  # Количество единиц
                        "amount": {
                            "value": f"{amount:.2f}",  # Стоимость за единицу
                            "currency": "RUB"
                        },
                        "vat_code": 1,  # Код НДС (1 - без НДС)
                        "payment_subject": "service", # Признак предмета расчета
                        "payment_mode": "full_payment", # Признак способа расчета
                    }
                ]
            }
        }, f"{idempotence_key}-{user_id}")

        return {
            "payment_id": payment.id,
            "confirmation_url": payment.confirmation.confirmation_url
        }

    def check_payment_status(self, payment_id: str) -> str:
        """
        Проверка статуса платежа.
        :param payment_id: ID платежа в системе ЮKassa.
        :return: Статус платежа ('pending', 'succeeded', 'canceled' и т.д.).
        """
        payment = Payment.find_one(payment_id)
        return payment.status

    def get_payment_data(self, payment_id: str) -> dict:
        """
        Получение данных о платеже.
        :param payment_id: ID платежа в системе ЮKassa.
        :return: Словарь с данными о платеже.
        """
        payment = Payment.find_one(payment_id)
        return {
            "id": payment.id,
            "status": payment.status,
            "amount": payment.amount.value,
            "currency": payment.amount.currency,
            "created_at": payment.created_at,
            "paid_at": payment.paid_at if payment.paid_at else None
        }