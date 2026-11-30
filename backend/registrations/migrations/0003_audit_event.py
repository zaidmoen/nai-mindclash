"""Add an independent audit table without modifying registration or payment rows."""
from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("registrations", "0002_member_payment")]
    operations = [
        migrations.CreateModel(
            name="AuditEvent",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True, db_index=True)),
                ("actor", models.CharField(db_index=True, max_length=150)),
                ("actor_id", models.CharField(blank=True, default="", max_length=64)),
                ("action", models.CharField(choices=[
                    ("pay_member", "Confirm member payment"),
                    ("unpay_member", "Revoke member payment"),
                    ("pay_team", "Confirm team payment"),
                    ("assign_individual", "Assign individual"),
                    ("form_team", "Form team"),
                    ("add_member", "Add member"),
                    ("approve", "Approve team"),
                    ("reject", "Reject team"),
                    ("pending", "Return to pending"),
                    ("delete_team", "Delete registration"),
                    ("export_csv", "Export registrations"),
                ], db_index=True, max_length=32)),
                ("channel", models.CharField(default="operations", max_length=24)),
                ("team_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("member_id", models.PositiveBigIntegerField(blank=True, null=True)),
                ("before", models.JSONField(blank=True, default=dict)),
                ("after", models.JSONField(blank=True, default=dict)),
                ("changed", models.BooleanField(default=True)),
            ],
            options={
                "ordering": ["-created_at", "-pk"],
                "indexes": [models.Index(fields=["team_id", "-created_at"], name="audit_team_time_idx")],
                "verbose_name": "Audit event",
                "verbose_name_plural": "Audit trail",
            },
        ),
    ]
