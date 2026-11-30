"""Add the self-reported organizer name; leave prior audit history unchanged."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("registrations", "0003_audit_event")]
    operations = [
        migrations.AddField(
            model_name="auditevent", name="operator_name",
            field=models.CharField(blank=True, db_index=True, default="", max_length=150),
        ),
    ]
