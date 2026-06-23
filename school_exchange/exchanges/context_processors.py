# exchanges/context_processors.py
from django.db.models import Q
from .models import Exchange

def pending_exchanges_count(request):
    if request.user.is_authenticated:
        user = request.user

        # Demandes en attente reçues (vous êtes propriétaire)
        pending_received = Exchange.objects.filter(
            material__owner=user,
            status='en_attente'
        ).count()

        # Échanges mis à jour (accepté/refusé) depuis votre dernière connexion,
        # où vous êtes impliqué (demandeur ou propriétaire)
        updated_exchanges = Exchange.objects.filter(
            Q(requester=user) | Q(material__owner=user)
        ).filter(
            status__in=['accepte', 'refuse'],
            updated_at__gte=user.last_login if user.last_login else user.date_joined
        ).count()

        return {
            'pending_exchanges_count': pending_received,
            'updated_exchanges_count': updated_exchanges,
        }
    return {
        'pending_exchanges_count': 0,
        'updated_exchanges_count': 0,
    }