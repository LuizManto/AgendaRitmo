import uuid
from django.db import models
from negocios.models import Estabelecimento, Profissional, Servico, DURACAO_MAXIMA, DURACAO_MINIMA
from .utils import normalizar_telefone
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q, F, DateTimeField
from decimal import Decimal
from datetime import timedelta

PRAZO_ACEITE_HORAS = 24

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


class StatusAgendamento(models.IntegerChoices):
    AGENDADO = 0, "Agendado"
    CANCELADO_CLIENTE = 1, "Cancelado pelo Cliente"
    CANCELADO_PROFISSIONAL = 2, "Cancelado pelo Profissional"
    CONCLUIDO = 3, "Concluído"
    FALTOU = 4, "Faltou"
    CANCELADO_SEM_ACEITE = 5, "Cancelado sem Aceite do Cliente"


class Agendamento(models.Model):
    estabelecimento = models.ForeignKey(
        Estabelecimento, on_delete=models.PROTECT, related_name="agendamentos"
    )
    profissional = models.ForeignKey(
        Profissional, on_delete=models.PROTECT, related_name="agendamentos"
    )
    servico = models.ForeignKey(
        Servico, on_delete=models.PROTECT, related_name="agendamentos"
    )
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="agendamentos"
    )
    inicio = models.DateTimeField()
    fim = models.DateTimeField()
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    duracao_minutos = models.PositiveIntegerField(
        validators = [MinValueValidator(DURACAO_MINIMA),
        MaxValueValidator(DURACAO_MAXIMA),
        ])
    status = models.PositiveSmallIntegerField(choices=StatusAgendamento.choices, default=StatusAgendamento.AGENDADO)
    token_cancelamento = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    criado_em = models.DateTimeField(auto_now_add=True)



    def save(self, *args, **kwargs):
        if not self.pk:
            self.duracao_minutos = self.servico.duracao_minutos
            self.preco = self.servico.preco
            self.fim = self.inicio + timedelta(minutes=self.duracao_minutos)
        else:
            antigo = Agendamento.objects.get(pk=self.pk)
            if antigo.inicio != self.inicio:
                self.fim = self.inicio + timedelta(minutes=self.duracao_minutos)
        super().save(*args, **kwargs)




    def clean(self):
        erros = {}

        if not self.estabelecimento_id:
            return
        
        if self.profissional_id and self.profissional.estabelecimento_id != self.estabelecimento_id:
            erros["profissional"] = "Este profissional não pertence ao estabelecimento!"

        if self.servico_id and self.servico.estabelecimento_id != self.estabelecimento_id:
            erros["servico"] = "Este serviço não faz parte deste estabelecimento!"

        if self.cliente_id and self.cliente.estabelecimento_id != self.estabelecimento_id:
            erros["cliente"] = "Este cliente não possui ligação com este estabelecimento!"

        if erros:
            raise ValidationError(erros)

    class Meta:
        ordering = ["inicio"]
        constraints = [
            models.CheckConstraint(
                condition=Q(preco__gte=Decimal("0.00")),
                name="agendamento_preco_nao_negativo",
            ),
            models.CheckConstraint(
                condition=Q(fim__gt=F("inicio")),
                name="agendamento_fim_maior_que_inicio",
            )
        ]

    def __str__(self):
        return f"{self.cliente} - {self.servico} - {self.inicio:%d/%m %H:%M}"


class VersaoTermos(models.Model):
    versao = models.CharField(max_length=20, unique=True)
    texto = models.CharField()
    publicado_em = DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.versao

class ConsentimentoLGPD(models.Model):
    cliente = models.ForeignKey(
        Cliente, on_delete=models.PROTECT, related_name="consentimento"
    )
    termos = models.ForeignKey(
        VersaoTermos, on_delete=models.PROTECT, related_name="consentimento"
    )

    aceito_em = models.DateTimeField(auto_now_add=True)
    ip = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["cliente", "termos"],
                name="unique_consentimento_por_cliente_e_termos",
                violation_error_message="Este cliente já aceitou esta versão dos termos!"
            ),
        ]