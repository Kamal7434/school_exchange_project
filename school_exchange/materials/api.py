# materials/api.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Material, Category
from django.utils import timezone


def _get_post_data(request):
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body)
        except json.JSONDecodeError:
            return {}
    return request.POST


def api_material_list(request):
    """Liste publique des matériels disponibles (GET)."""
    materials = Material.objects.filter(is_available=True).values(
        'id', 'title', 'description', 'condition',
        'category__name', 'owner__username',
        'date_posted', 'is_available'
    )
    return JsonResponse(list(materials), safe=False)


@csrf_exempt
def api_add_material(request):
    """Ajouter un matériel (POST), nécessite authentification."""
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return JsonResponse({'error': 'Authentification requise.'}, status=401)

        data = _get_post_data(request)
        title = data.get('title')
        description = data.get('description')
        category_id = data.get('category_id')
        condition = data.get('condition', 'bon')

        if not (title and description and category_id):
            return JsonResponse({'success': False, 'error': 'Champs obligatoires manquants.'}, status=400)

        try:
            category = Category.objects.get(pk=category_id)
        except (Category.DoesNotExist, ValueError):
            return JsonResponse({'success': False, 'error': 'Catégorie introuvable.'}, status=404)

        material = Material.objects.create(
            title=title,
            description=description,
            category=category,
            condition=condition,
            owner=request.user,
            date_posted=timezone.now()
        )
        return JsonResponse({'success': True, 'material_id': material.pk})
    return JsonResponse({'detail': 'Méthode POST requise.'}, status=405)