from django.contrib import admin
from .models import Estabelecimento, Profissional, Servico

@admin.register(Estabelecimento)
class EstabelecimentoAdmin(admin.ModelAdmin):
    list_display = ("nome", "slug", "dono", "ativo")
    search_fields = ("nome", "slug")
    list_filter = ("ativo",)

@admin.register(Profissional)
class ProfissionalAdmin(admin.ModelAdmin):
    list_display = ("nome", "estabelecimento", "ativo")
    list_filter = ("estabelecimento", "ativo")

@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
    list_display = ("nome", "estabelecimento", "preco", "duracao_minutos", "ativo")
    list_filter = ("estabelecimento", "ativo",)