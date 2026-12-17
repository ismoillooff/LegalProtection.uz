from django.test import TestCase

from apps.cases import services
from apps.cases.models import CaseStatus
from apps.cases.selectors import get_active_case, get_case_by_thread, list_user_cases
from apps.users.models import TelegramUser


class CaseServiceTests(TestCase):
    def setUp(self):
        self.user = TelegramUser.objects.create(telegram_id=100, first_name="Ali")

    def test_create_case(self):
        case = services.create_case_for_user(
            self.user,
            topic_name="Ali",
            group_chat_id=-100123,
            message_thread_id=7,
            first_message_text="muammo",
        )
        self.assertEqual(case.status, CaseStatus.NEW)
        self.assertEqual(case.message_thread_id, 7)

    def test_get_active_case(self):
        case = services.create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-1, message_thread_id=1
        )
        self.assertEqual(get_active_case(self.user), case)

    def test_closed_case_not_active(self):
        case = services.create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-1, message_thread_id=1
        )
        services.close_case(case)
        self.assertIsNone(get_active_case(self.user))
        case.refresh_from_db()
        self.assertIsNotNone(case.closed_at)

    def test_get_case_by_thread(self):
        case = services.create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-555, message_thread_id=99
        )
        found = get_case_by_thread(-555, 99)
        self.assertEqual(found, case)
        self.assertIsNone(get_case_by_thread(-555, 12345))

    def test_set_status(self):
        case = services.create_case_for_user(
            self.user, topic_name="Ali", group_chat_id=-1, message_thread_id=1
        )
        services.set_case_status(case, CaseStatus.IN_PROGRESS)
        case.refresh_from_db()
        self.assertEqual(case.status, CaseStatus.IN_PROGRESS)

    def test_list_user_cases(self):
        for i in range(3):
            services.create_case_for_user(
                self.user, topic_name="Ali", group_chat_id=-1, message_thread_id=i
            )
        self.assertEqual(len(list_user_cases(self.user)), 3)
