from django.test import SimpleTestCase

from Bot.keyboards import inline
from Bot.services.message_utils import extract_message, is_command, is_internal_note
from Bot.tests.factories import fake_message


class MessageUtilsTests(SimpleTestCase):
    def test_extract_text(self):
        extracted = extract_message(fake_message(text="muammo"))
        self.assertEqual(extracted.message_type, "text")
        self.assertEqual(extracted.text, "muammo")

    def test_is_command(self):
        self.assertTrue(is_command(fake_message(text="/close")))
        self.assertFalse(is_command(fake_message(text="salom")))

    def test_is_internal_note(self):
        self.assertTrue(is_internal_note(fake_message(text="bu #internal eslatma")))
        self.assertFalse(is_internal_note(fake_message(text="oddiy javob")))


class CallbackDataTests(SimpleTestCase):
    def test_stable_callback_data(self):
        self.assertEqual(inline.case_detail_cb(5), "case:detail:5")
        self.assertEqual(inline.case_add_message_cb(5), "case:add_message:5")
        self.assertEqual(inline.payment_click_cb(9), "payment:click:9")
        self.assertEqual(inline.MENU_NEW_CASE, "menu:new_case")
