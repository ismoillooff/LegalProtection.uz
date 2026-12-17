from django.urls import path

from . import views

urlpatterns = [
    path("public/", views.public_content, name="cms-public"),
    path("leads/", views.create_lead, name="cms-create-lead"),
    path("session/", views.session_view, name="cms-session"),
    path("login/", views.login_view, name="cms-login"),
    path("logout/", views.logout_view, name="cms-logout"),
    path("admin/data/", views.admin_data, name="cms-admin-data"),
    path("admin/settings/", views.admin_settings, name="cms-admin-settings"),
    path("admin/texts/", views.admin_texts, name="cms-admin-texts"),
    path("admin/finance/", views.admin_finance, name="cms-admin-finance"),
    path(
        "admin/finance/entries/",
        views.admin_finance_entries,
        name="cms-admin-finance-entries",
    ),
    path(
        "admin/finance/entries/<int:pk>/",
        views.admin_finance_entry_detail,
        name="cms-admin-finance-entry-detail",
    ),
    path("admin/<str:resource>/", views.admin_collection, name="cms-admin-collection"),
    path("admin/<str:resource>/<int:pk>/", views.admin_detail, name="cms-admin-detail"),
]
