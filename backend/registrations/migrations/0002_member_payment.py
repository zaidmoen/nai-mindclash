from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [("registrations", "0001_initial")]
    operations = [
        migrations.AddField(model_name="member", name="paid_at", field=models.DateTimeField(blank=True, null=True)),
        migrations.AddField(model_name="member", name="paid_by", field=models.CharField(blank=True, default="", max_length=150)),
    ]
