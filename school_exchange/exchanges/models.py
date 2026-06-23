from django.db import models
from django.conf import settings
from materials.models import Material

class Exchange(models.Model):
    STATUS_CHOICES = [
        ('en_attente', 'En attente'),
        ('accepte', 'Accepté'),
        ('refuse', 'Refusé'),
    ]

    requester = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='exchange_requests',
        verbose_name="Demandeur"
    )
    material = models.ForeignKey(
        Material,
        on_delete=models.CASCADE,
        related_name='exchanges',
        verbose_name="Matériel concerné"
    )

    # 🆕 Matériel proposé en échange (optionnel)
    offered_material = models.ForeignKey(
        Material,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='offered_in_exchanges',
        verbose_name="Matériel proposé en échange"
    )
    # 🆕 Somme d'argent proposée (optionnelle)
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="Montant proposé (FCFA)"
    )

    message = models.TextField(verbose_name="Message", blank=True)
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='en_attente',
        verbose_name="Statut"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Échange {self.id} - {self.material.title}"

    @property
    def owner(self):
        return self.material.owner