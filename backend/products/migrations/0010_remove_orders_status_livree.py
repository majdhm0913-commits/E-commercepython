from django.db import migrations, models


def forwards_convert_livree(apps, schema_editor):
    Orders = apps.get_model("products", "Orders")
    Orders.objects.filter(status="livree").update(status="payee")


class Migration(migrations.Migration):

    dependencies = [
        ("products", "0009_orders_user"),
    ]

    operations = [
        migrations.RunPython(forwards_convert_livree, migrations.RunPython.noop),
        migrations.AlterField(
            model_name="orders",
            name="status",
            field=models.CharField(
                choices=[
                    ("en_attente", "En attente"),
                    ("payee", "Payée"),
                ],
                default="en_attente",
                max_length=20,
            ),
        ),
    ]
