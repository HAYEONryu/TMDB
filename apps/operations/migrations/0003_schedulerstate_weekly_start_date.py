from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [('operations', '0002_scheduledjobrun_lease_token_and_more')]

    operations = [
        migrations.AddField(
            model_name='schedulerstate',
            name='weekly_start_date',
            field=models.DateField(null=True),
        ),
    ]
