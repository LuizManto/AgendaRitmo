from django.db import models
from django.conf import settings
from django.db.models.fields import PositiveIntegerField
from .utils import gerar_slug, RESERVADOS
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from django.db.models import Q, F
from decimal import Decimal

DURACAO_MINIMA = 5
DURACAO_MAXIMA = 480

# Tabela de Estabelecimento
class Estabelecimento(models.Model):
    nome = models.CharField(max_length=120)
    slug = models.SlugField(max_length=120, unique=True, blank=True)
    dono = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
    )
    telefone = models.CharField(max_length=20, blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    ativo = models.BooleanField(default=True)

    #config do slug
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = gerar_slug(
                self.nome,
                lambda s: Estabelecimento.objects.filter(slug=s).exists(),
                padrao="estabelecimento",
                reservados=RESERVADOS,
            )
        super().save(*args, **kwargs)

    
    def __str__(self):
        return self.nome



# Tabela dos profissionais
class Profissional(models.Model):
    nome = models.CharField(max_length=120)
    estabelecimento = models.ForeignKey(
            Estabelecimento, on_delete=models.CASCADE, related_name="profissionais"
        )
    slug = models.SlugField(max_length=120, blank=True)
    ativo = models.BooleanField(default=True)

    # "Unique Together", sintex atual (UniqueConstraint), garante que não tenha dois slugs iguais
    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["estabelecimento", "slug"],
                name="unique_slug_por_estabelecimento",
            )
        ]

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = gerar_slug(
                self.nome,
                lambda s: Profissional.objects.filter(
                    estabelecimento=self.estabelecimento, slug=s
                ).exists(),
                padrao="profissional"
            )
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nome




# Tabela de Serviço
class Servico(models.Model):
    nome = models.CharField(max_length=100)
    estabelecimento = models.ForeignKey(
        Estabelecimento, on_delete=models.CASCADE, related_name="servicos"
    )
    duracao_minutos = models.PositiveIntegerField(
        validators=[MinValueValidator(DURACAO_MINIMA),
        MaxValueValidator(DURACAO_MAXIMA),
        ]
    )
    preco = models.DecimalField(max_digits=8, decimal_places=2, 
        validators=[MinValueValidator(Decimal("0.00"))],)
    ativo = models.BooleanField(default=True)


    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(duracao_minutos__gte=DURACAO_MINIMA, duracao_minutos__lte=DURACAO_MAXIMA),
                name="servico_duracao_valida",
            ),
            models.CheckConstraint(
                condition=Q(preco__gte=Decimal("0.00")),
                name="servico_preco_nao_negativo",
            ),
            models.UniqueConstraint(
                fields=["estabelecimento", "nome"],
                name="unique_servico_por_estabelecimento",
                violation_error_message="Já existe um serviço com este nome neste estabelecimento.",
            ),
        ]

    def __str__(self):
        return self.nome



# Tabelas De Disponibilidade
class DiaSemana(models.IntegerChoices):
    SEGUNDA = 0, "Segunda-feira"
    TERCA = 1, "Terça-feira"
    QUARTA = 2, "Quarta-feira"
    QUINTA = 3, "Quinta-feira"
    SEXTA = 4, "Sexta-feira"
    SABADO = 5, "Sábado"
    DOMINGO = 6, "Domingo"


class Disponibilidade(models.Model):
    profissional = models.ForeignKey(
        Profissional, on_delete=models.CASCADE, related_name="disponibilidades"
    )
    dia = models.PositiveSmallIntegerField(choices=DiaSemana.choices)
    hora_inicio = models.TimeField()
    hora_fim = models.TimeField()


    class Meta:
        ordering = ["dia", "hora_inicio"]
        constraints = [
            models.CheckConstraint(
                condition=Q(hora_fim__gt=F("hora_inicio")),
                name="disponibilidade_fim_depois_do_inicio",
            ),
            models.UniqueConstraint(
                fields=["profissional", "dia", "hora_inicio"],
                name="disponibilidade_inicio_unico_por_dia",
                violation_error_message="Já existe um intervalo começando nesse horário para este dia.",
            )
        ]

    def clean(self):
        if self.hora_inicio and self.hora_fim:
            conflitos = Disponibilidade.objects.filter(
                profissional=self.profissional,
                dia=self.dia,
                hora_inicio__lt=self.hora_fim,
                hora_fim__gt=self.hora_inicio,
            ).exclude(pk=self.pk)

            if conflitos.exists():
                outro = conflitos.first()
                raise ValidationError(
                    f"Coincide com o intervalo {outro.hora_inicio:%H:%M}-{outro.hora_fim:%H:%M}."
                )

    def __str__(self):
        return f"{self.profissional} - {self.get_dia_display()} {self.hora_inicio:%H:%M}-{self.hora_fim:%H:%M}"