from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Diseno

admin.site.site_header = "AIS · Panel del catálogo"
admin.site.site_title = "AIS Panel"
admin.site.index_title = "Administración"


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ("nombre", "orden")
    list_editable = ("orden",)
    search_fields = ("nombre",)


@admin.register(Diseno)
class DisenoAdmin(admin.ModelAdmin):
    change_list_template = "admin/catalogo/diseno/change_list.html"
    list_display = ("vista", "titulo", "categoria", "activo", "destacado", "creado")
    list_display_links = ("vista", "titulo")
    list_editable = ("activo", "destacado")
    list_filter = ("activo", "destacado", "categoria")
    search_fields = ("titulo", "descripcion")
    list_per_page = 40
    actions = ["mostrar", "ocultar"]

    @admin.display(description="Vista")
    def vista(self, obj):
        if obj.imagen:
            return format_html('<img src="{}" style="height:54px;width:54px;object-fit:cover;border-radius:4px">',
                               obj.imagen_chica.url)
        return "—"

    @admin.action(description="Mostrar en el catálogo")
    def mostrar(self, request, qs):
        qs.update(activo=True)

    @admin.action(description="Ocultar del catálogo")
    def ocultar(self, request, qs):
        qs.update(activo=False)
