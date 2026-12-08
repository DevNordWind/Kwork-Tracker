from aiogram import Dispatcher

from kworktracker.presentation.aiogram.filter_ import IsAdminFilter

from .router import make_error_router, make_main_router, make_project_router


def make_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    dp.include_router(make_main_router())
    dp.include_router(make_project_router())
    dp.include_router(make_error_router())

    for observer in dp.observers.values():
        observer.filter(IsAdminFilter())

    return dp
