"""Router registration. Order matters: specific routers before catch-alls."""
from __future__ import annotations

from aiogram import Dispatcher

from Bot.middlewares import DjangoConnectionMiddleware, GroupFilterMiddleware

from . import admin_commands, admin_panel, cases, group, menu, payment_history, payments, start


def register_handlers(dp: Dispatcher) -> None:
    # Recycle stale Django DB connections first, before any handler/filter
    # touches the ORM (fixes "the connection is closed" after idle periods).
    dp.update.outer_middleware(DjangoConnectionMiddleware())
    dp.update.outer_middleware(GroupFilterMiddleware())

    # Group/topic routers first so lawyer replies never fall into user handlers.
    dp.include_router(admin_commands.router)
    dp.include_router(payments.group_router)  # payment-amount capture before forwarding
    dp.include_router(group.router)

    # Private-chat routers.
    # /payment must consume both allowed and denied calls before onboarding and
    # the final user-message forwarder can see the command.
    dp.include_router(payment_history.router)
    dp.include_router(start.router)
    dp.include_router(admin_panel.router)  # admin-only; before user catch-all
    dp.include_router(menu.router)
    dp.include_router(cases.router)  # catch-all for user content, keep last
