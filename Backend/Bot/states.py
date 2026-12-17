"""FSM states for the private-chat user flow."""
from aiogram.fsm.state import State, StatesGroup


class Onboarding(StatesGroup):
    waiting_phone = State()


class NewCase(StatesGroup):
    waiting_message = State()


class PaymentFlow(StatesGroup):
    waiting_amount = State()


class AdminPanel(StatesGroup):
    waiting_amount = State()        # "enter payment amount" panel button
    waiting_balance_add = State()   # adding balance to a selected user
    waiting_balance_sub = State()   # subtracting balance from a selected user
