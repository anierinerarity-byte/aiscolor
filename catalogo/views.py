import re
from urllib.parse import quote

from django import forms
from django.conf import settings
from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .models import Categoria, Diseno


def lista(request):
    qs = Diseno.objects.filter(activo=True).select_related("categoria")
    q = request.GET.get("q", "").strip()
    cat = request.GET.get("cat", "")
    if q:
        qs = qs.filter(Q(titulo__icontains=q) | Q(descripcion__icontains=q))
    if cat:
        qs = qs.filter(categoria__slug=cat)
    pagina = Paginator(qs, 24).get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)
    return render(request, "catalogo/lista.html", {
        "pagina": pagina, "q": q, "cat": cat, "qs": params.urlencode(),
        "categorias": Categoria.objects.filter(disenos__activo=True).distinct(),
    })


def detalle(request, pk):
    d = get_object_or_404(Diseno.objects.select_related("categoria"), pk=pk, activo=True)
    relacionados = []
    if d.categoria_id:
        relacionados = Diseno.objects.filter(activo=True, categoria_id=d.categoria_id).exclude(pk=pk)[:4]
    return render(request, "catalogo/detalle.html", {"d": d, "relacionados": relacionados})


@require_POST
def alternar(request, pk):
    d = get_object_or_404(Diseno, pk=pk, activo=True)
    sel = list(request.session.get("seleccion", []))
    if d.pk in sel:
        sel.remove(d.pk)
        activo = False
    else:
        sel.append(d.pk)
        activo = True
    request.session["seleccion"] = sel
    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return JsonResponse({"seleccionado": activo, "total": len(sel), "codigo": d.codigo})
    nxt = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(nxt, allowed_hosts={request.get_host()}):
        nxt = "/"
    return redirect(nxt)


@require_POST
def vaciar(request):
    request.session["seleccion"] = []
    return redirect("seleccion")


def seleccion(request):
    ids = request.session.get("seleccion", [])
    por_id = {d.pk: d for d in Diseno.objects.filter(pk__in=ids, activo=True)}
    disenos = [por_id[i] for i in ids if i in por_id]
    lineas = [f"- {d.codigo} · {d.titulo}" for d in disenos]
    texto = f"Hola, me interesan estos diseños de {settings.NEGOCIO_NOMBRE}:\n" + "\n".join(lineas)
    wa = ""
    if settings.WHATSAPP_NUMERO and disenos:
        numero = re.sub(r"\D", "", settings.WHATSAPP_NUMERO)
        wa = f"https://wa.me/{numero}?text={quote(texto)}"
    return render(request, "catalogo/seleccion.html", {"disenos": disenos, "texto": texto, "wa": wa})


_validador = forms.ImageField()


def _titulo_desde_archivo(nombre):
    base = re.sub(r"\.[^.]+$", "", nombre)
    base = re.sub(r"[_\-]+", " ", base).strip()
    return (base[:1].upper() + base[1:])[:120] or "Diseño"


@staff_member_required
def subida_multiple(request):
    categorias = Categoria.objects.all()
    if request.method == "POST":
        archivos = request.FILES.getlist("imagenes")
        titulos = request.POST.getlist("titulo")
        descs = request.POST.getlist("descripcion")
        cat = None
        nueva = request.POST.get("nueva_categoria", "").strip()
        if nueva:
            cat = Categoria.objects.filter(nombre__iexact=nueva).first() or Categoria.objects.create(nombre=nueva)
        elif request.POST.get("categoria"):
            cat = Categoria.objects.filter(pk=request.POST["categoria"]).first()
        publicar = request.POST.get("activo") == "on"

        ok, errores = 0, []
        for i, f in enumerate(archivos):
            try:
                _validador.clean(f)
                f.seek(0)
                titulo = (titulos[i] if i < len(titulos) else "").strip() or _titulo_desde_archivo(f.name)
                desc = (descs[i] if i < len(descs) else "").strip()
                Diseno.objects.create(titulo=titulo[:120], descripcion=desc, imagen=f, categoria=cat, activo=publicar)
                ok += 1
            except ValidationError:
                errores.append(f"{f.name}: no es una imagen válida")
            except Exception as e:  # noqa
                errores.append(f"{f.name}: {e}")

        if request.headers.get("X-Requested-With") == "XMLHttpRequest":
            return JsonResponse({"ok": ok, "errores": errores})
        if ok:
            messages.success(request, f"Se subieron {ok} diseño(s).")
        for e in errores:
            messages.error(request, e)
        if not archivos:
            messages.warning(request, "Selecciona al menos una imagen.")
        return redirect("subida_multiple")
    return render(request, "catalogo/subir.html", {"categorias": categorias})
