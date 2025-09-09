from bot.services.google_sheet_service import GoogleSheetsService
from bot.config import Config

gs_service = GoogleSheetsService(Config.SPREADSHEET_ID)

sheet_name = 'member_list'
headers = ['user_id', 'username', 'Дата подписки', 'Дата окончания', 'Статус доступа', 'Примечание']

def update_user_field_by_username(username: str, field_name: str, new_value, sheet_name: str = sheet_name) -> bool:
    """
    Обновляет значение поля для пользователя с заданным username.
    :param username: Значение username для поиска строки.
    :param field_name: Название столбца для обновления.
    :param new_value: Новое значение для поля.
    :param sheet_name: Название листа (по умолчанию 'member_list').
    :return: True, если обновление прошло успешно, False — иначе.
    """
    try:
        sheet = gs_service.get_sheet(sheet_name)
        headers = sheet.row_values(1)
        username_col = headers.index('username') + 1  # Индекс столбца username (1-based)
        field_col = headers.index(field_name) + 1     # Индекс столбца для обновления (1-based)
        all_values = sheet.get_all_values()

        for idx, row in enumerate(all_values[1:], start=2):  # Пропускаем заголовок, индексация строк с 2
            if str(row[username_col - 1]) == str(username):
                sheet.update_cell(idx, field_col, new_value)
                print(f"Обновлено поле '{field_name}' для username={username} на значение: {new_value}")
                return True
        print(f"username={username} не найден в листе {sheet_name}.")
        return False
    except Exception as e:
        print(f"Ошибка при обновлении поля '{field_name}' для username={username}: {e}")
        return False


def get_data() -> list[dict]:
    gs_service.check_and_create_sheet(sheet_name, headers)
    data = gs_service.get_current_data(sheet_name)
    print(data)
    return data

def add_row(username: str, status: str, extra: str, user_id: int = 0, date_pod: str = None,  last_pay: str = None):
    gs_service.check_and_create_sheet(sheet_name, headers)

    result = get_data()

    check = False
    for row in result:
        if row.get('username') == username:
            check = True
            break
    
    if check:
        print('Такоой пользователь уже существует')
    else:
        data = {
            'user_id': user_id,
            'username': username,
            'Дата подписки': date_pod,
            'Дата окончания': last_pay,
            'Статус доступа': status,
            'Примечание': extra
        }

        gs_service.save_data(data, sheet_name)
        print('Пользователь добавлен')

