# exchanges/views.py
from django.db.models import Q
from django.views.generic import ListView, DetailView, CreateView, UpdateView
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Exchange
from .forms import ExchangeForm, ExchangeStatusForm
from materials.models import Material


class ExchangeListView(LoginRequiredMixin, ListView):
    model = Exchange
    template_name = 'exchanges/exchange_list.html'
    context_object_name = 'exchanges'

    def get_queryset(self):
        user = self.request.user
        return Exchange.objects.filter(
            Q(requester=user) | Q(material__owner=user)
        ).distinct().order_by('-created_at')


class ExchangeCreateView(LoginRequiredMixin, CreateView):
    model = Exchange
    form_class = ExchangeForm
    template_name = 'exchanges/exchange_form.html'

    def dispatch(self, request, *args, **kwargs):
        self.material = get_object_or_404(Material, pk=kwargs['material_pk'])
        if self.material.owner == request.user:
            messages.error(request, "Vous ne pouvez pas échanger votre propre matériel.")
            return redirect('material_detail', pk=self.material.pk)
        if not self.material.is_available:
            messages.error(request, "Ce matériel n'est plus disponible.")
            return redirect('material_detail', pk=self.material.pk)
        return super().dispatch(request, *args, **kwargs)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['requester'] = self.request.user
        kwargs['target_material'] = self.material
        return kwargs

    def form_valid(self, form):
        form.instance.requester = self.request.user
        form.instance.material = self.material
        messages.success(self.request, "Votre demande d'échange a été envoyée.")
        return super().form_valid(form)

    def get_success_url(self):
        return reverse_lazy('exchange_detail', kwargs={'pk': self.object.pk})


class ExchangeDetailView(LoginRequiredMixin, DetailView):
    model = Exchange
    template_name = 'exchanges/exchange_detail.html'
    context_object_name = 'exchange'

class ExchangeUpdateStatusView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Exchange
    form_class = ExchangeStatusForm
    template_name = 'exchanges/exchange_form.html'

    def test_func(self):
        exchange = self.get_object()
        return self.request.user == exchange.material.owner

    def form_valid(self, form):
        exchange = form.instance
        new_status = form.cleaned_data['status']

        if new_status == 'accepte':
            # 1. Rendre le matériel demandé indisponible
            material = exchange.material
            material.is_available = False
            material.save()

            # 2. Si un matériel a été proposé, le rendre indisponible aussi
            if exchange.offered_material:
                offered = exchange.offered_material
                offered.is_available = False
                offered.save()

            # 3. Refuser automatiquement les autres demandes en attente sur ce matériel
            Exchange.objects.filter(
                material=material,
                status='en_attente'
            ).exclude(pk=exchange.pk).update(status='refuse')

            if exchange.offered_material:
                Exchange.objects.filter(
                    material=exchange.offered_material,
                    status='en_attente'
                ).update(status='refuse')

            # Sauvegarder le formulaire (le statut passe à 'accepte')
            self.object = form.save()
            messages.success(self.request, "Échange accepté ! Vous pouvez maintenant contacter le demandeur.")

            # Redirection vers la page de contact
            return redirect('exchange_accepted', pk=exchange.pk)

        elif new_status == 'refuse':
            self.object = form.save()
            messages.success(self.request, "Échange refusé.")
            return redirect('exchange_list')

        # Pour tout autre statut (improbable ici)
        self.object = form.save()
        messages.success(self.request, f"Statut mis à jour : {exchange.get_status_display()}.")
        return redirect('exchange_list')

    def get_success_url(self):
        # Fallback (non utilisé pour les cas gérés ci-dessus)
        return reverse_lazy('exchange_list')
    
class ExchangeAcceptedView(LoginRequiredMixin, UserPassesTestMixin, DetailView):
    model = Exchange
    template_name = 'exchanges/exchange_accepted.html'
    context_object_name = 'exchange'

    def test_func(self):
        exchange = self.get_object()
        # Seul le propriétaire peut voir cette page, et uniquement si accepté
        return self.request.user == exchange.material.owner and exchange.status == 'accepte'