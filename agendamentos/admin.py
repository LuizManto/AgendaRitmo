from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display=("estabelecimento", "nome", "telefone")
    search_fields=("nome", "telefone")
    list_filter=("estabelecimento",)
    readonly_fields=("criado_em",)

