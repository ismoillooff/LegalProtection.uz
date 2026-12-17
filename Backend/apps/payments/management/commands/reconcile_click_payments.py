"""Poll Click's Merchant API and credit pending payments that were paid.

Safety net for lost Click Prepare/Complete callbacks (Click's outbound
firewall + Cloudflare hop drop them intermittently). Run periodically via
the legalprotection-click-reconcile.timer systemd unit.
"""
from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.payments.providers import click


class Command(BaseCommand):
    help = "Credit pending payments that Click's Merchant API reports as paid."

    def add_arguments(self, parser):
        parser.add_argument(
            "--max-age-days",
            type=int,
            default=3,
            help="Only reconcile payments created within this many days (default 3).",
        )

    def handle(self, *args, **options):
        credited = click.reconcile_pending_payments(max_age_days=options["max_age_days"])
        if credited:
            self.stdout.write(self.style.SUCCESS(f"Credited payments: {credited}"))
        else:
            self.stdout.write("No pending Click payments to credit.")
