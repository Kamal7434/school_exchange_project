# core/views.py
from django.views.generic import TemplateView
from materials.models import Material

class HomeView(TemplateView):
    template_name = 'core/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['latest_materials'] = Material.objects.filter(is_available=True).order_by('-date_posted')[:6]
        return context

class AboutView(TemplateView):
    template_name = 'core/about.html'