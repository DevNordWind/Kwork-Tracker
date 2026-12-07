from aiogram import Dispatcher

from kworktracker.presentation.aiogram.filter_ import IsAdminFilter

from .router import make_main_router


def make_dispatcher() -> Dispatcher:
    dp = Dispatcher()

    dp.include_router(make_main_router())

    for observer in dp.observers.values():
        observer.filter(IsAdminFilter())

    return dp
