from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("ads", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="adspot",
            name="title",
            field=models.CharField(
                verbose_name="Nome do anúncio",
                max_length=100,
                default="Anúncio",
            ),
            preserve_default=False,
        ),
        migrations.AddField(
            model_name="adspot",
            name="position",
            field=models.CharField(
                verbose_name="Posição",
                max_length=20,
                choices=[
                    ("rail_left", "Lateral Esquerda"),
                    ("rail_right", "Lateral Direita"),
                    ("footer", "Rodapé"),
                ],
                default="footer",
            ),
            preserve_default=False,
        ),
    ]
