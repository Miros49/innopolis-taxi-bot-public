from aiogram import types
from loader import cache_routes
from view import messages, buttons, keyboards
from database import crud
from core import config
from utils.switchers import admin as sw_admin
from states import utils as st_utils
from core.config import Languages


async def admins_menu(message: types.Message):
    language = Languages.RUS

    if message.text == buttons.back[language]:
        await sw_admin.main_menu(message.from_user.id, language=language)
    elif message.text == buttons.add_admin[language]:
        await sw_admin.add_admin(message.from_user.id, language=language)
    elif message.text == buttons.delete_admin[language]:
        await sw_admin.delete_admin(message.from_user.id, language=language)
    else:
        await message.answer(
            text=messages.USE_ONLY_BUTTONS[language],
            reply_markup=keyboards.cars_menu(language=Languages.RUS))


async def add_admin(message: types.Message):
    language = Languages.RUS

    if message.text == buttons.back[language]:
        return await sw_admin.admins_menu(message.from_user.id, language=language)

    try:
        if message.text[0] != '@' and ' ' not in message.text:
            crud.add_admin_without_id(message.text)
            await message.answer(f'Готово! Теперь @{message.text} администратор 👨‍💻')
        else:
            await message.answer('Неверный формат ввода')
    except Exception as e:
        print(e)
        await message.answer('Неверный формат ввода')

    await sw_admin.admins_menu(message.from_user.id, language=language)


async def delete_admin(message: types.Message):
    language = Languages.RUS

    if message.text == buttons.back[language]:
        return await sw_admin.admins_menu(message.from_user.id, language=language)

    admins = crud.get_admins_usernames()

    if message.text[1:] not in admins:
        return await message.answer(
            text=messages.USE_ONLY_BUTTONS[language],
            reply_markup=keyboards.delete_admin_kb(
                admins_usernames=crud.get_admins_usernames(),
                language=language
            )
        )

    crud.delete_admin(message.text[1:])
    await message.answer(f'Пользователь {message.text} больше не является администратором')
    await sw_admin.admins_menu(message.from_user.id, language=language)
