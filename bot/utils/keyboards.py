from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup

class Keyboards:

    @staticmethod
    def example_keyboard():
        return ReplyKeyboardMarkup(keyboard=[
            [
                KeyboardButton(text='Текст 1'),
                KeyboardButton(text='Текст 2'),

            ]
        ], resize_keyboard=True, one_time_keyboard=False, )
    
    @staticmethod
    def inline_pay():
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Купить подписку', callback_data='pay_inl')]
        ])
    
    @staticmethod
    def inline_pay_continue():
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Продлить', callback_data='pay_inl')]
        ])
    
    @staticmethod
    def inline_payments():
        return InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text='Оплатить', callback_data='pay_inl')]
        ])
    
    @staticmethod
    def admin_menu():
        return ReplyKeyboardMarkup(keyboard=[
            [KeyboardButton(text='Добавление диспетчеров')],
            [KeyboardButton(text='Удаление диспетчеров')],
            [KeyboardButton(text='Выйти')]
        ], resize_keyboard=True)