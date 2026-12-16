from django.db import models
from negocios.models import Estabelecimento
from .utils import normalizar_telefone
from django.core.exceptions import ValidationError

class Cliente(models.Model):
    estabelecimento = models.ForeignKey(
        Estabelecimento, on_delete=models.PROTECT, related_name="clientes"
    )
    nome = models.CharField(max_length=120)
    telefone = models.CharField(max_length=20)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["estabelecimento", "telefone"],
                name="unique_telefone_por_cliente",
                violation_error_message="Esse número ja esta cadastrado nesse estabelecimento!"
            ),
        ]

    def clean(self):
        try:
            self.telefone = normalizar_telefone(self.telefone)
        except ValueError as e:
            raise ValidationError({"telefone": str(e)})

    def save(self, *args, **kwargs):
        self.telefone = normalizar_telefone(self.telefone)
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome