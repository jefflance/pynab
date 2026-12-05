from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("nabairqualityd", "0008_alter_config_localisation"),
    ]

    operations = [
        migrations.AddField(
            model_name="config",
            name="aqicn_token",
            field=models.TextField(default=None, null=True),
        ),
    ]
