from django.conf import settings

def negocio(request):
    ids = set(request.session.get("seleccion", [])) if hasattr(request, "session") else set()
    return {
        "NEGOCIO": settings.NEGOCIO_NOMBRE,
        "seleccion_ids": ids,
        "seleccion_total": len(ids),
    }
