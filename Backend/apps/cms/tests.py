import json
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from apps.cases.services import create_case_for_user
from apps.payments import services as payment_services
from apps.payments.models import CashFlowEntry, Payment
from apps.users.models import TelegramUser

from .models import SiteSettings, SiteText, SocialLink, Video, WebsiteLead


class CmsApiTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = get_user_model().objects.create_user(
            username="cms-admin",
            password="Strong-test-password-918!",
            is_staff=True,
        )

    def setUp(self):
        self.client = Client(enforce_csrf_checks=True)

    def login(self):
        session = self.client.get(reverse("cms-session")).json()
        response = self.client.post(
            reverse("cms-login"),
            data=json.dumps({"username": "cms-admin", "password": "Strong-test-password-918!"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=session["csrf_token"],
        )
        self.assertEqual(response.status_code, 200)

    def test_public_content_is_available_without_login(self):
        response = self.client.get(reverse("cms-public"))
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("settings", payload)
        self.assertIn("services", payload)
        self.assertIn("cases", payload)
        self.assertIn("texts", payload)
        self.assertNotIn("telegram_channel_id", payload["settings"])

    def test_admin_data_requires_staff_session(self):
        response = self.client.get(reverse("cms-admin-data"))
        self.assertEqual(response.status_code, 401)

    def test_staff_can_edit_settings(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.patch(
            reverse("cms-admin-settings"),
            data=json.dumps({"site_name": "Yangi nom", "phone": "+998 90 123 45 67"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        public = self.client.get(reverse("cms-public")).json()
        self.assertEqual(public["settings"]["site_name"], "Yangi nom")
        self.assertEqual(public["settings"]["phone"], "+998 90 123 45 67")

    def test_staff_can_add_youtube_url(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.post(
            reverse("cms-admin-collection", kwargs={"resource": "videos"}),
            data=json.dumps(
                {
                    "youtube_url": "https://youtu.be/abcdefghijk",
                    "title": "Test video",
                    "category": "Test",
                    "duration": "1:00",
                    "description": "Test tavsifi",
                }
            ),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)
        self.assertTrue(Video.objects.filter(youtube_id="abcdefghijk").exists())

    def test_selecting_featured_video_unselects_previous_video(self):
        self.login()
        previous = Video.objects.order_by("sort_order", "pk").first()
        self.assertIsNotNone(previous)
        previous.featured = True
        previous.save(update_fields=("featured",))
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.post(
            reverse("cms-admin-collection", kwargs={"resource": "videos"}),
            data=json.dumps(
                {
                    "youtube_url": "https://youtube.com/watch?v=ZYXwvutsrQP",
                    "title": "Yangi tanlangan video",
                    "category": "Test",
                    "featured": True,
                }
            ),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(Video.objects.filter(featured=True).count(), 1)
        self.assertEqual(Video.objects.get(featured=True).youtube_id, "ZYXwvutsrQP")
        self.assertTrue(response.json()["featured"])

    def test_public_content_exposes_only_active_social_links(self):
        SocialLink.objects.create(platform="telegram", url="https://t.me/example", is_active=True)
        SocialLink.objects.create(
            platform="facebook", url="https://facebook.com/example", is_active=False
        )
        payload = self.client.get(reverse("cms-public")).json()
        self.assertIn("social_links", payload)
        platforms = [link["platform"] for link in payload["social_links"]]
        self.assertEqual(platforms, ["telegram"])

    def test_staff_can_create_update_and_delete_social_link(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        created = self.client.post(
            reverse("cms-admin-collection", kwargs={"resource": "social_links"}),
            data=json.dumps({"platform": "instagram", "url": "https://instagram.com/example"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(created.status_code, 201)
        pk = created.json()["pk"]
        self.assertEqual(created.json()["platform_label"], "Instagram")

        updated = self.client.patch(
            reverse("cms-admin-detail", kwargs={"resource": "social_links", "pk": pk}),
            data=json.dumps({"url": "https://instagram.com/updated"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(SocialLink.objects.get(pk=pk).url, "https://instagram.com/updated")

        deleted = self.client.delete(
            reverse("cms-admin-detail", kwargs={"resource": "social_links", "pk": pk}),
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(SocialLink.objects.filter(pk=pk).exists())

    def test_social_link_rejects_unknown_platform(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.post(
            reverse("cms-admin-collection", kwargs={"resource": "social_links"}),
            data=json.dumps({"platform": "tiktok", "url": "https://tiktok.com/@example"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 400)
        self.assertIn("platform", response.json())

    def test_mutation_rejects_missing_csrf_token(self):
        self.login()
        response = self.client.patch(
            reverse("cms-admin-settings"),
            data=json.dumps({"site_name": "Ruxsatsiz"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

    @patch("apps.cms.views.send_message", return_value={"ok": True})
    def test_contact_lead_is_saved_and_sent_to_configured_channel(self, send_message_mock):
        settings_obj = SiteSettings.load()
        settings_obj.telegram_channel_id = "-1001234567890"
        settings_obj.save()
        response = self.client.post(
            reverse("cms-create-lead"),
            data=json.dumps(
                {
                    "kind": "contact",
                    "name": "Ali Valiyev",
                    "phone": "+998 90 123 45 67",
                    "email": "ali@example.com",
                    "topic": "Korporativ huquq",
                    "message": "Maslahat olishni xohlayman.",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        lead = WebsiteLead.objects.get()
        self.assertTrue(lead.telegram_delivered)
        send_message_mock.assert_called_once()
        self.assertEqual(send_message_mock.call_args.args[0], "-1001234567890")

    def test_lead_is_preserved_when_channel_is_not_configured(self):
        response = self.client.post(
            reverse("cms-create-lead"),
            data=json.dumps(
                {
                    "kind": "booking",
                    "name": "Test User",
                    "phone": "+998901234567",
                    "service": "Korporativ huquq",
                    "preferred_date": "2026-08-01",
                    "preferred_time": "10:00",
                }
            ),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 503)
        lead = WebsiteLead.objects.get()
        self.assertFalse(lead.telegram_delivered)
        self.assertTrue(lead.telegram_error)

    def test_staff_can_bulk_upsert_site_texts(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.patch(
            reverse("cms-admin-texts"),
            data=json.dumps(
                {"texts": {"home.hero.title": "Yangi sarlavha", "footer.note": "Yangi izoh"}}
            ),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["texts"]["home.hero.title"], "Yangi sarlavha")
        self.assertEqual(self.client.get(reverse("cms-public")).json()["texts"]["footer.note"], "Yangi izoh")

        response = self.client.patch(
            reverse("cms-admin-texts"),
            data=json.dumps({"texts": {"home.hero.title": "Yangilandi"}}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(SiteText.objects.get(key="home.hero.title").value, "Yangilandi")
        self.assertEqual(SiteText.objects.filter(key="home.hero.title").count(), 1)

    def test_text_bulk_update_is_validated_before_any_write(self):
        SiteText.objects.create(key="existing.key", value="Old")
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.patch(
            reverse("cms-admin-texts"),
            data=json.dumps(
                {"texts": {"existing.key": "Should not persist", "bad key": "Invalid"}}
            ),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 400)
        self.assertEqual(SiteText.objects.get(key="existing.key").value, "Old")

    def test_text_mutation_requires_csrf(self):
        self.login()
        response = self.client.patch(
            reverse("cms-admin-texts"),
            data=json.dumps({"texts": {"home.title": "No"}}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 403)

    def _create_finance_payment(self):
        telegram_user = TelegramUser.objects.create(
            telegram_id=998877,
            username="finance-user",
            first_name="Finance",
            phone_number="+998901112233",
        )
        case = create_case_for_user(
            telegram_user,
            topic_name="Finance case",
            group_chat_id=-1001,
            message_thread_id=77,
        )
        return Payment.objects.create(case=case, amount="125000.00", provider=Payment.Provider.PAYME)

    def test_finance_api_returns_totals_full_payment_and_breakdowns(self):
        payment = self._create_finance_payment()
        with patch.object(payment_services.notify, "send_message"):
            payment_services.mark_paid_and_notify(payment, transaction_id="payme-123")
        CashFlowEntry.objects.create(
            direction=CashFlowEntry.Direction.EXPENSE,
            kind=CashFlowEntry.Kind.MANUAL,
            amount="25000.00",
            currency="UZS",
            description="Office expense",
            created_by=self.user,
        )
        self.login()
        response = self.client.get(reverse("cms-admin-finance"), {"q": "finance-user"})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["summary"]["income"], "125000")
        self.assertEqual(payload["summary"]["expense"], "25000")
        self.assertEqual(payload["summary"]["net"], "100000")
        self.assertEqual(payload["payments"]["pagination"]["total"], 1)
        item = payload["payments"]["items"][0]
        self.assertEqual(item["provider_transaction_id"], "payme-123")
        self.assertEqual(item["case"]["message_thread_id"], 77)
        self.assertEqual(item["user"]["telegram_id"], 998877)
        self.assertIn("transactions", item)
        self.assertTrue(any(row["value"] == "paid" for row in payload["breakdowns"]["payment_status"]))

    def test_staff_can_create_update_and_delete_manual_cashflow(self):
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.post(
            reverse("cms-admin-finance-entries"),
            data=json.dumps(
                {
                    "direction": "expense",
                    "kind": "manual",
                    "amount": "45000.50",
                    "description": "Office rent",
                    "details": {"receipt": "A-1"},
                }
            ),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 201)
        entry_id = response.json()["id"]
        entry = CashFlowEntry.objects.get(pk=entry_id)
        self.assertEqual(entry.created_by, self.user)
        self.assertFalse(entry.is_automatic)

        response = self.client.patch(
            reverse("cms-admin-finance-entry-detail", kwargs={"pk": entry_id}),
            data=json.dumps({"amount": "50000", "description": "Updated rent"}),
            content_type="application/json",
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["amount"], "50000")

        response = self.client.delete(
            reverse("cms-admin-finance-entry-detail", kwargs={"pk": entry_id}),
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(CashFlowEntry.objects.filter(pk=entry_id).exists())

    def test_automatic_cashflow_cannot_be_changed_through_finance_api(self):
        payment = self._create_finance_payment()
        with patch.object(payment_services.notify, "send_message"):
            payment_services.mark_paid_and_notify(payment)
        entry = CashFlowEntry.objects.get(payment=payment, kind=CashFlowEntry.Kind.PAYMENT)
        self.login()
        token = self.client.get(reverse("cms-session")).json()["csrf_token"]
        response = self.client.delete(
            reverse("cms-admin-finance-entry-detail", kwargs={"pk": entry.pk}),
            HTTP_X_CSRFTOKEN=token,
        )
        self.assertEqual(response.status_code, 403)
        self.assertTrue(CashFlowEntry.objects.filter(pk=entry.pk).exists())
