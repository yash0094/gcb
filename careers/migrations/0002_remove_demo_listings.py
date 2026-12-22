from django.db import migrations


def delete_demo_listings(apps, schema_editor):
    apps.get_model("careers", "JobListing").objects.filter(is_demo=True).delete()


class Migration(migrations.Migration):
    # PostgreSQL cannot alter a table in the same transaction that just deleted linked rows.
    atomic = False

    dependencies = [("careers", "0001_initial")]

    operations = [
        migrations.RunPython(delete_demo_listings, migrations.RunPython.noop),
        migrations.RemoveField(model_name="joblisting", name="is_demo"),
    ]
