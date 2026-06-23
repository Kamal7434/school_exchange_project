# exchanges/api.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404
from .models import Exchange
from materials.models import Material
from django.db.models import Q


def _get_post_data(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body)
        except json.JSONDecodeError:
            return {}
    return request.POST


def api_exchange_list(request):
    """Liste des échanges de l'utilisateur connecté (GET)."""
    if request.user.is_authenticated:
        exchanges = Exchange.objects.filter(
            Q(requester=request.user) | Q(material__owner=request.user)
        ).distinct().order_by('-created_at').values(
            'id', 'material__title', 'requester__username',
            'material__owner__username', 'status', 'created_at'
        )
        return JsonResponse(list(exchanges), safe=False)
    return JsonResponse({'error': 'Authentification requise.'}, status=401)


@csrf_exempt
def api_request_exchange(request):
    """Demander un échange (POST). Nécessite d'être connecté."""
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentification requise.'}, status=401)

        data = _get_post_data(request)
        material_id = data.get('material_id')
        offered_id = data.get('offered_material_id')
        amount = data.get('amount')
        message = data.get('message', '')

        if not material_id:
            return JsonResponse({'success': False, 'error': 'ID du matériel demandé obligatoire.'}, status=400)

        material = get_object_or_404(Material, pk=material_id, is_available=True)
        if material.owner == request.user:
            return JsonResponse({'success': False, 'error': 'Vous ne pouvez pas échanger votre propre matériel.'}, status=400)

        offered = None
        if offered_id:
            try:
                offered = Material.objects.get(pk=offered_id, owner=request.user, is_available=True)
            except Material.DoesNotExist:
                return JsonResponse({'success': False, 'error': 'Matériel proposé introuvable ou non disponible.'}, status=400)

        exchange = Exchange.objects.create(
            requester=request.user,
            material=material,
            offered_material=offered,
            amount=amount if amount else None,
            message=message,
            status='en_attente'
        )
        return JsonResponse({'success': True, 'exchange_id': exchange.id})
    return JsonResponse({'detail': 'Méthode POST requise.'}, status=405)


@csrf_exempt
def api_update_exchange(request, pk):
    """Accepter ou refuser un échange (POST). Propriétaire uniquement."""
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentification requise.'}, status=401)

        exchange = get_object_or_404(Exchange, pk=pk)
        if exchange.material.owner != request.user:
            return JsonResponse({'success': False, 'error': 'Permission refusée.'}, status=403)

        data = _get_post_data(request)
        new_status = data.get('status')
        if new_status not in ['accepte', 'refuse']:
            return JsonResponse({'success': False, 'error': 'Statut invalide.'}, status=400)

        exchange.status = new_status
        exchange.save()

        if new_status == 'accepte':
            material = exchange.material
            material.is_available = False
            material.save()

            if exchange.offered_material:
                offered = exchange.offered_material
                offered.is_available = False
                offered.save()

            # Refuser les autres demandes en attente sur le même matériel
            Exchange.objects.filter(material=material, status='en_attente').exclude(pk=exchange.pk).update(status='refuse')
            if exchange.offered_material:
                Exchange.objects.filter(material=exchange.offered_material, status='en_attente').update(status='refuse')

        return JsonResponse({'success': True, 'status': exchange.status})
    return JsonResponse({'detail': 'Méthode POST requise.'}, status=405)