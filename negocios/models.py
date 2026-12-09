from django.db import models
from django.conf import settings
from django.db.models.fields import PositiveIntegerField
from .utils import gerar_slug, RESERVADOS
from django.core.validators import MinValueValidator, MaxValueValidator
from django.db.models import Q
from decimal import Decimal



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
        validators=[MinValueValidator(5),
        MaxValueValidator(480),
        ]
    )
    preco = models.DecimalField(max_digits=8, decimal_places=2, 
        validators=[MinValueValidator(Decimal("0.00"))],)
    ativo = models.BooleanField(default=True)


    class Meta:
        constraints = [
            models.CheckConstraint(
                condition=Q(duracao_minutos__gte=5, duracao_minutos__lte=480),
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
