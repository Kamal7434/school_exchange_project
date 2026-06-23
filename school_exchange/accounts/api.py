# accounts/api.py
import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth import authenticate, login
from .forms import UserRegisterForm


def _get_post_data(request):
    """Récupère les données POST quel que soit le Content-Type (form ou JSON)."""
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body)
        except json.JSONDecodeError:
            return {}
    return request.POST


@csrf_exempt
def api_register(request):
    if request.method == 'POST':
        data = _get_post_data(request)
        form = UserRegisterForm(data)
        if form.is_valid():
            user = form.save()
            return JsonResponse({'success': True, 'message': 'Utilisateur créé.'})
        else:
            return JsonResponse({'success': False, 'errors': form.errors}, status=400)
    return JsonResponse({'detail': 'Méthode POST requise.'}, status=405)


@csrf_exempt
def api_login(request):
    if request.method == 'POST':
        data = _get_post_data(request)
        username = data.get('username')
        password = data.get('password')
        if not username or not password:
            return JsonResponse({'success': False, 'error': 'username et password sont obligatoires.'}, status=400)

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return JsonResponse({'success': True, 'message': 'Connecté.'})
        else:
            return JsonResponse({'success': False, 'error': 'Identifiants invalides.'}, status=400)
    return JsonResponse({'detail': 'Méthode POST requise.'}, status=405)