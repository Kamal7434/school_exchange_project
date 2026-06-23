# materials/models.py
from django.db import models
from django.conf import settings
from django.utils import timezone
from django.utils.text import slugify

class Category(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="Nom de la catégorie")
    slug = models.SlugField(max_length=100, unique=True, blank=True)  # blank=True autorise la valeur vide

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"
        ordering = ['name']

    def __str__(self):
        return self.name


class Material(models.Model):
    CONDITION_CHOICES = [
        ('neuf', 'Neuf'),
        ('tres_bon', 'Très bon état'),
        ('bon', 'Bon état'),
        ('acceptable', 'Acceptable'),
        ('use', 'Usé'),
    ]

    title = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='materials',
        verbose_name="Catégorie"
    )
    condition = models.CharField(
        max_length=20,
        choices=CONDITION_CHOICES,
        default='bon',
        verbose_name="État du matériel"
    )
    image = models.ImageField(upload_to='materials/', blank=True, null=True, verbose_name="Photo")
    date_posted = models.DateTimeField(default=timezone.now, verbose_name="Date de publication")
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='materials',
        verbose_name="Propriétaire"
    )
    is_available = models.BooleanField(default=True, verbose_name="Disponible")

    class Meta:
        ordering = ['-date_posted']
        verbose_name = "Matériel scolaire"
        verbose_name_plural = "Matériels scolaires"

    def __str__(self):
        return f"{self.title} ({self.owner.username})"