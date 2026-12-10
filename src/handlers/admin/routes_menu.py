from __future__ import annotations

from aiogram.fsm.context import FSMContext
from aiogram.types import Message
from sqlalchemy.ext.asyncio import AsyncSession

import i18n
import keyboards
from config import Languages, RouteState, point_name_max_len
from db import repositories
from handlers.admin import router
from handlers.admin.utils import send_list_with_header
from services import normalize_text
from states import AdminStates


async def show_routes_menu(message: Message, session: AsyncSession) -> None:
    language = Languages.RUS
    routes = await repositories.get_routes(session)
    await send_list_with_header(
        message,
        header=i18n.msg("ROUTES_MENU", language),
        items=routes,
        render_item=lambda r: f"{r.departure_point} - {r.arrival_point}\n",
        reply_markup=keyboards.route_menu(language=language),
    )


@router.message(AdminStates.routes_menu)
async def routes_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("add_route", language):
        await state.set_state(AdminStates.send_first_route_point)
        await message.answer(
            text=i18n.msg("SEND_FIRST_ROUTE_POINT", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if text == i18n.btn("delete_route", language):
        await state.set_state(AdminStates.delete_route)
        routes = await repositories.get_routes(session)
        await message.answer(
            text=i18n.msg("CHOICE_ROUTE_FOR_DELETING", language),
            reply_markup=keyboards.choice_routes_kb(
                routes=[f"{r.departure_point} - {r.arrival_point}" for r in routes],
                language=language,
            ),
        )
        return

    if text == i18n.btn("edit_route", language):
        await state.set_state(AdminStates.choice_route_for_edit)
        routes = await repositories.get_routes(session)
        await message.answer(
            text=i18n.msg("CHOICE_ROUTE_FOR_CONTINUE", language),
            reply_markup=keyboards.choice_routes_kb(
                routes=[f"{r.departure_point} - {r.arrival_point}" for r in routes],
                language=language,
            ),
        )
        return

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.main_menu)
        await message.answer(
            text=i18n.msg("ADMIN_MAIN_MENU", language),
            reply_markup=keyboards.admin_main_menu(language),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.route_menu(language=language),
    )


@router.message(AdminStates.delete_route)
async def delete_route(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    routes = await repositories.get_routes(session)
    route_map = {f"{r.departure_point} - {r.arrival_point}": r.id for r in routes}

    if text not in route_map:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.choice_routes_kb(list(route_map.keys()), language),
        )
        return

    route_id = route_map[text]
    await repositories.edit_route_active_state(session, route_id, RouteState.DELETED)

    await message.answer(i18n.msg("ROUTE_DELETED", language))
    await state.set_state(AdminStates.routes_menu)
    await show_routes_menu(message, session)


@router.message(AdminStates.send_first_route_point)
async def send_first_route_point(
    message: Message, state: FSMContext, session: AsyncSession
) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    if text and len(text) > point_name_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=point_name_max_len))
        return

    await state.update_data(first_point=text)
    await state.set_state(AdminStates.send_second_route_point)
    await message.answer(
        text=i18n.msg("SEND_SECOND_ROUTE_POINT", language),
        reply_markup=keyboards.back(language=language),
    )


@router.message(AdminStates.send_second_route_point)
async def send_second_route_point(message: Message, state: FSMContext) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.send_first_route_point)
        await message.answer(
            text=i18n.msg("SEND_FIRST_ROUTE_POINT", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if text and len(text) > point_name_max_len:
        await message.answer(i18n.msg("LEN_ERROR", language, max_len=point_name_max_len))
        return

    await state.update_data(second_point=text)
    await state.set_state(AdminStates.send_price_for_day)
    await message.answer(
        text=i18n.msg("SEND_PRICE_DURING_THE_DAY", language),
        reply_markup=keyboards.back(language=language),
    )


@router.message(AdminStates.send_price_for_day)
async def send_price_during_the_day(message: Message, state: FSMContext) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.send_second_route_point)
        await message.answer(
            text=i18n.msg("SEND_SECOND_ROUTE_POINT", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if not text or not text.isnumeric():
        await message.answer(i18n.msg("NOT_NUMBER", language))
        return

    await state.update_data(day_price=text)
    await state.set_state(AdminStates.send_price_for_night)
    await message.answer(
        text=i18n.msg("SEND_PRICE_DURING_THE_NIGHT", language),
        reply_markup=keyboards.back(language=language),
    )


@router.message(AdminStates.send_price_for_night)
async def send_price_during_the_night(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.send_price_for_day)
        await message.answer(
            text=i18n.msg("SEND_PRICE_DURING_THE_DAY", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if not text or not text.isnumeric():
        await message.answer(i18n.msg("NOT_NUMBER", language))
        return

    data = await state.get_data()
    await repositories.create_route(
        session,
        departure_point=data.get("first_point", ""),
        arrival_point=data.get("second_point", ""),
        price_during_the_day=int(data.get("day_price", 0)),
        price_during_the_night=int(text),
    )

    await message.answer(i18n.msg("ROUTE_CREATED", language))
    await state.set_state(AdminStates.routes_menu)
    await show_routes_menu(message, session)


@router.message(AdminStates.choice_route_for_edit)
async def choice_route_for_edit(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    routes = await repositories.get_routes(session)
    route_map = {f"{r.departure_point} - {r.arrival_point}": r.id for r in routes}

    if text not in route_map:
        await message.answer(
            text=i18n.msg("USE_ONLY_BUTTONS", language),
            reply_markup=keyboards.choice_routes_kb(list(route_map.keys()), language),
        )
        return

    route_id = route_map[text]
    await state.update_data(route_id=route_id)
    await state.set_state(AdminStates.edit_route_price_menu)

    route = await repositories.get_route(session, route_id)
    if not route:
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    await message.answer(
        text=i18n.msg(
            "EDIT_PRICE_MENU",
            language,
            route=f"{route.departure_point} - {route.arrival_point}",
            day_time_price=route.price_during_the_day,
            night_time_price=route.price_during_the_night,
        ),
        reply_markup=keyboards.edit_route_price(language=language),
    )


@router.message(AdminStates.edit_route_price_menu)
async def edit_route_price_menu(message: Message, state: FSMContext, session: AsyncSession) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)

    if text == i18n.btn("edit_night_time_price", language):
        await state.set_state(AdminStates.send_night_price_for_editing)
        await message.answer(
            text=i18n.msg("SEND_NEW_PRICE", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if text == i18n.btn("edit_day_time_price", language):
        await state.set_state(AdminStates.send_day_price_for_editing)
        await message.answer(
            text=i18n.msg("SEND_NEW_PRICE", language),
            reply_markup=keyboards.back(language=language),
        )
        return

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.choice_route_for_edit)
        routes = await repositories.get_routes(session)
        await message.answer(
            text=i18n.msg("CHOICE_ROUTE_FOR_CONTINUE", language),
            reply_markup=keyboards.choice_routes_kb(
                routes=[f"{r.departure_point} - {r.arrival_point}" for r in routes],
                language=language,
            ),
        )
        return

    await message.answer(
        text=i18n.msg("USE_ONLY_BUTTONS", language),
        reply_markup=keyboards.edit_route_price(language),
    )


@router.message(AdminStates.send_day_price_for_editing)
async def edit_price_during_the_day(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    await edit_price_snippet(message, state, session, is_edit_day_price=True)


@router.message(AdminStates.send_night_price_for_editing)
async def edit_price_during_the_night(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
) -> None:
    await edit_price_snippet(message, state, session, is_edit_day_price=False)


async def edit_price_snippet(
    message: Message,
    state: FSMContext,
    session: AsyncSession,
    *,
    is_edit_day_price: bool,
) -> None:
    language = Languages.RUS
    text = normalize_text(message.text)
    data = await state.get_data()
    route_id = data.get("route_id")
    if not route_id:
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return

    if text == i18n.btn("back", language):
        await state.set_state(AdminStates.edit_route_price_menu)
        route = await repositories.get_route(session, route_id)
        if not route:
            await state.set_state(AdminStates.routes_menu)
            await show_routes_menu(message, session)
            return
        await message.answer(
            text=i18n.msg(
                "EDIT_PRICE_MENU",
                language,
                route=f"{route.departure_point} - {route.arrival_point}",
                day_time_price=route.price_during_the_day,
                night_time_price=route.price_during_the_night,
            ),
            reply_markup=keyboards.edit_route_price(language=language),
        )
        return

    if not text or not text.isnumeric():
        await message.answer(i18n.msg("NOT_NUMBER", language))
        return

    if is_edit_day_price:
        await repositories.edit_price_during_the_day(session, route_id, int(text))
    else:
        await repositories.edit_price_during_the_night(session, route_id, int(text))

    await message.answer(i18n.msg("PRICE_EDITED", language))
    await state.set_state(AdminStates.edit_route_price_menu)
    route = await repositories.get_route(session, route_id)
    if not route:
        await state.set_state(AdminStates.routes_menu)
        await show_routes_menu(message, session)
        return
    await message.answer(
        text=i18n.msg(
            "EDIT_PRICE_MENU",
            language,
            route=f"{route.departure_point} - {route.arrival_point}",
            day_time_price=route.price_during_the_day,
            night_time_price=route.price_during_the_night,
        ),
        reply_markup=keyboards.edit_route_price(language=language),
    )
