from django.views.generic import TemplateView
from django.contrib.auth.mixins import LoginRequiredMixin
from materials.models import Material
from exchanges.models import Exchange
from accounts.models import User
from django.db.models import Q


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user
        context['my_materials'] = Material.objects.filter(owner=user).count()
        context['my_exchanges'] = Exchange.objects.filter(
            Q(requester=user) | Q(material__owner=user)
        ).distinct().count()
        context['total_materials'] = Material.objects.count()
        context['total_exchanges'] = Exchange.objects.count()
        context['total_users'] = User.objects.count()
        context['recent_activities'] = Exchange.objects.filter(
            Q(requester=user) | Q(material__owner=user)
        ).distinct().order_by('-updated_at')[:5]
        return context