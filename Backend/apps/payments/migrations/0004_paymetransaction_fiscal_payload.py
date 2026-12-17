from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("payments", "0003_clicktransaction"),
    ]

    operations = [
        migrations.AddField(
            model_name="paymetransaction",
            name="fiscal_payload",
            field=models.JSONField(blank=True, null=True),
        ),
    ]
