# materials/views.py
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView,View
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.urls import reverse_lazy
from django.contrib import messages
from .models import Material, Category
from .forms import MaterialForm
from django.shortcuts import get_object_or_404, redirect
from django.db.models import Q 

class MaterialListView(ListView):
    model = Material
    template_name = 'materials/material_list.html'
    context_object_name = 'materials'
    paginate_by = 9

    def get_queryset(self):
        queryset = Material.objects.filter(is_available=True)

        category_slug = self.request.GET.get('categorie')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)

        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )

        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class MaterialDetailView(DetailView):
    model = Material
    template_name = 'materials/material_detail.html'
    context_object_name = 'material'


class MaterialCreateView(LoginRequiredMixin, CreateView):
    model = Material
    form_class = MaterialForm
    template_name = 'materials/material_form.html'
    success_url = reverse_lazy('material_list')

    def form_valid(self, form):
        form.instance.owner = self.request.user
        messages.success(self.request, "Matériel ajouté avec succès !")
        return super().form_valid(form)


class MaterialUpdateView(LoginRequiredMixin, UserPassesTestMixin, UpdateView):
    model = Material
    form_class = MaterialForm
    template_name = 'materials/material_form.html'
    success_url = reverse_lazy('material_list')

    def test_func(self):
        material = self.get_object()
        return self.request.user == material.owner

    def form_valid(self, form):
        messages.success(self.request, "Matériel modifié avec succès.")
        return super().form_valid(form)


class MaterialDeleteView(LoginRequiredMixin, UserPassesTestMixin, DeleteView):
    model = Material
    template_name = 'materials/material_confirm_delete.html'
    success_url = reverse_lazy('material_list')

    def test_func(self):
        material = self.get_object()
        return self.request.user == material.owner

    def delete(self, request, *args, **kwargs):
        messages.success(request, "Matériel supprimé.")
        return super().delete(request, *args, **kwargs)
    
    
class MyMaterialsView(LoginRequiredMixin, ListView):
    model = Material
    template_name = 'materials/material_my_list.html'
    context_object_name = 'materials'

    def get_queryset(self):
        queryset = Material.objects.filter(owner=self.request.user)
        query = self.request.GET.get('q')
        if query:
            queryset = queryset.filter(
                Q(title__icontains=query) | Q(description__icontains=query)
            )
        return queryset.order_by('-date_posted')


class MaterialReactivateView(LoginRequiredMixin, UserPassesTestMixin, View):
    """Remet un matériel en ligne (is_available = True)"""
    def test_func(self):
        material = get_object_or_404(Material, pk=self.kwargs['pk'])
        return self.request.user == material.owner

    def post(self, request, pk):
        material = get_object_or_404(Material, pk=pk)
        material.is_available = True
        material.save()
        messages.success(request, f"'{material.title}' est de nouveau disponible.")
        return redirect('my_materials')