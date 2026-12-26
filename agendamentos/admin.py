from django.contrib import admin
from .models import Cliente, Agendamento

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display=("estabelecimento", "nome", "telefone")
    search_fields=("nome", "telefone")
    list_filter=("estabelecimento",)
    readonly_fields=("criado_em",)

@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ("cliente", "profissional", "servico", "inicio", "status")
    list_filter = ("estabelecimento", "profissional", "status", )
    search_fields = ("cliente__nome", "cliente__telefone")
    readonly_fields = ("fim", "preco", "duracao_minutos", "token_cancelamento", "criado_em")
