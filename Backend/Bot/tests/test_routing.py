from unittest.mock import AsyncMock, patch

from asgiref.sync import async_to_sync
from django.test import TestCase

from apps.cases.models import Case, CaseMessage, CaseStatus
from apps.cases.services import create_case_for_user
from apps.users.models import TelegramUser
from Bot.handlers import group
from Bot.services import routing
from Bot.tests.factories import fake_message


class RoutingTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=555, first_name="Ali")
        self.case = create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-100, message_thread_id=12
        )

    def test_group_reply_routed_to_user_and_saved(self):
        fake_bot = AsyncMock()
        msg = fake_message(text="Javob", chat_id=-100, chat_type="supergroup", message_thread_id=12, from_user_id=999)
        with patch.object(routing, "get_bot", return_value=fake_bot):
            async_to_sync(routing.send_group_reply_to_user)(self.case, msg)

        fake_bot.copy_message.assert_awaited_once()
        kwargs = fake_bot.copy_message.await_args.kwargs
        self.assertEqual(kwargs["chat_id"], self.user.telegram_id)
        saved = CaseMessage.objects.get(case=self.case)
        self.assertEqual(saved.sender_type, CaseMessage.SenderType.LAWYER)

    def test_user_message_routed_to_topic_and_saved(self):
        fake_bot = AsyncMock()
        msg = fake_message(text="Muammo", chat_id=555, from_user_id=555)
        with patch.object(routing, "get_bot", return_value=fake_bot):
            async_to_sync(routing.send_user_message_to_topic)(self.case, msg)

        fake_bot.copy_message.assert_awaited_once()
        kwargs = fake_bot.copy_message.await_args.kwargs
        self.assertEqual(kwargs["chat_id"], self.case.group_chat_id)
        self.assertEqual(kwargs["message_thread_id"], 12)
        saved = CaseMessage.objects.get(case=self.case)
        self.assertEqual(saved.sender_type, CaseMessage.SenderType.USER)


class GroupHandlerGuardTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=777, first_name="Vali")
        self.case = create_case_for_user(
            self.user, topic_name="Vali", group_chat_id=-100, message_thread_id=20
        )

    def test_bot_own_message_ignored(self):
        msg = fake_message(text="echo", chat_id=-100, chat_type="supergroup", message_thread_id=20, is_bot=True)
        with patch.object(group.routing, "send_group_reply_to_user", new=AsyncMock()) as send:
            async_to_sync(group.handle_topic_message)(msg)
        send.assert_not_awaited()

    def test_admin_command_not_forwarded(self):
        msg = fake_message(text="/close", chat_id=-100, chat_type="supergroup", message_thread_id=20, from_user_id=999)
        with patch.object(group.routing, "send_group_reply_to_user", new=AsyncMock()) as send:
            async_to_sync(group.handle_topic_message)(msg)
        send.assert_not_awaited()

    def test_internal_note_not_forwarded(self):
        msg = fake_message(text="#internal eslatma", chat_id=-100, chat_type="supergroup", message_thread_id=20, from_user_id=999)
        with patch.object(group.routing, "send_group_reply_to_user", new=AsyncMock()) as send:
            async_to_sync(group.handle_topic_message)(msg)
        send.assert_not_awaited()

    def test_real_reply_forwarded(self):
        msg = fake_message(text="Salom mijoz", chat_id=-100, chat_type="supergroup", message_thread_id=20, from_user_id=999)
        with patch.object(group.routing, "send_group_reply_to_user", new=AsyncMock()) as send:
            async_to_sync(group.handle_topic_message)(msg)
        send.assert_awaited_once()
