import uuid
import django.db.models.deletion
from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Team",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("registration_id", models.UUIDField(default=uuid.uuid4, editable=False, unique=True)),
                ("name", models.CharField(max_length=80)),
                ("name_key", models.CharField(editable=False, max_length=255, unique=True)),
                ("leader_email", models.EmailField(max_length=254)),
                ("status", models.CharField(choices=[("pending", "Pending"), ("approved", "Approved"), ("rejected", "Rejected")], default="pending", max_length=12)),
                ("consent_at", models.DateTimeField()),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["-created_at"]},
        ),
        migrations.CreateModel(
            name="Member",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("full_name", models.CharField(max_length=120)),
                ("student_id", models.CharField(max_length=12, unique=True)),
                ("major", models.CharField(max_length=120)),
                ("whatsapp", models.CharField(max_length=16)),
                ("academic_year", models.PositiveSmallIntegerField(blank=True, null=True)),
                ("is_leader", models.BooleanField(default=False)),
                ("team", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="members", to="registrations.team")),
            ],
            options={"ordering": ["-is_leader", "id"]},
        ),
        migrations.AddConstraint(
            model_name="member",
            constraint=models.UniqueConstraint(condition=models.Q(is_leader=True), fields=("team",), name="one_leader_per_team"),
        ),
    ]
