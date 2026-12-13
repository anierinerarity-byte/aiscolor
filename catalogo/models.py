from io import BytesIO
from pathlib import Path

from django.core.files.base import ContentFile
from django.db import models
from django.db.models.signals import post_delete
from django.dispatch import receiver
from django.urls import reverse
from django.utils.text import slugify


class Categoria(models.Model):
    nombre = models.CharField("Nombre", max_length=80, unique=True)
    slug = models.SlugField(max_length=90, unique=True, blank=True)
    orden = models.PositiveIntegerField("Orden", default=0)

    class Meta:
        ordering = ["orden", "nombre"]
        verbose_name = "categoría"
        verbose_name_plural = "categorías"

    def save(self, *args, **kwargs):
        if not self.slug:
            base = slugify(self.nombre) or "categoria"
            slug, n = base, 2
            while Categoria.objects.exclude(pk=self.pk).filter(slug=slug).exists():
                slug, n = f"{base}-{n}", n + 1
            self.slug = slug
        super().save(*args, **kwargs)

    def __str__(self):
        return self.nombre


class Diseno(models.Model):
    titulo = models.CharField("Título", max_length=120)
    descripcion = models.TextField("Descripción", blank=True)
    imagen = models.ImageField("Imagen", upload_to="disenos/%Y/%m/")
    miniatura = models.ImageField(upload_to="miniaturas/%Y/%m/", blank=True, editable=False)
    categoria = models.ForeignKey(Categoria, verbose_name="Categoría", null=True, blank=True,
                                  on_delete=models.SET_NULL, related_name="disenos")
    activo = models.BooleanField("Visible en el catálogo", default=True)
    destacado = models.BooleanField("Destacado", default=False)
    creado = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-destacado", "-creado", "-id"]
        verbose_name = "diseño"
        verbose_name_plural = "diseños"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._img_orig = self.imagen.name

    @property
    def codigo(self):
        return f"AIS-{self.pk:04d}" if self.pk else "AIS-----"

    def get_absolute_url(self):
        return reverse("detalle", args=[self.pk])

    def __str__(self):
        return f"{self.codigo} · {self.titulo}"

    def _hacer_miniatura(self):
        from PIL import Image, ImageOps
        self.imagen.open("rb")
        with Image.open(self.imagen) as im:
            im = ImageOps.exif_transpose(im)
            im.thumbnail((720, 720))
            if im.mode not in ("RGB", "RGBA"):
                im = im.convert("RGBA" if "transparency" in im.info else "RGB")
            buf = BytesIO()
            im.save(buf, "WEBP", quality=82)
        self.imagen.close()
        self.miniatura.save(Path(self.imagen.name).stem + ".webp", ContentFile(buf.getvalue()), save=False)

    def save(self, *args, **kwargs):
        cambio = self.imagen.name != self._img_orig
        super().save(*args, **kwargs)
        if self.imagen and (cambio or not self.miniatura):
            if self.miniatura:
                self.miniatura.delete(save=False)
            self._hacer_miniatura()
            super().save(update_fields=["miniatura"])
        self._img_orig = self.imagen.name

    @property
    def imagen_chica(self):
        return self.miniatura if self.miniatura else self.imagen


@receiver(post_delete, sender=Diseno)
def borrar_archivos(sender, instance, **kwargs):
    for campo in (instance.imagen, instance.miniatura):
        if campo:
            campo.delete(save=False)
