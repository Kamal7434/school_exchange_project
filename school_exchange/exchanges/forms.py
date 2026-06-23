# exchanges/forms.py
from django import forms
from .models import Exchange
from materials.models import Material


class ExchangeForm(forms.ModelForm):
    class Meta:
        model = Exchange
        fields = ['offered_material', 'amount', 'message']
        widgets = {
            'message': forms.Textarea(attrs={
                'rows': 3,
                'placeholder': 'Expliquez pourquoi vous souhaitez échanger...'
            }),
            'amount': forms.NumberInput(attrs={
                'placeholder': 'Ex: 5000',
                'min': '0',
                'step': '100'
            })
        }

    def __init__(self, *args, **kwargs):
        self.requester = kwargs.pop('requester', None)
        self.target_material = kwargs.pop('target_material', None)
        super().__init__(*args, **kwargs)

        if self.requester:
            self.fields['offered_material'].queryset = Material.objects.filter(
                owner=self.requester,
                is_available=True
            ).exclude(pk=self.target_material.pk if self.target_material else None)
        else:
            self.fields['offered_material'].queryset = Material.objects.none()

        # Les deux champs restent facultatifs individuellement
        self.fields['offered_material'].required = False
        self.fields['amount'].required = False

    def clean(self):
        cleaned_data = super().clean()
        offered = cleaned_data.get('offered_material')
        amount = cleaned_data.get('amount')

        if not offered and not amount:
            raise forms.ValidationError(
                "Vous devez proposer au moins un matériel en échange ou un montant."
            )

        return cleaned_data


class ExchangeStatusForm(forms.ModelForm):
    class Meta:
        model = Exchange
        fields = ['status']
        widgets = {
            'status': forms.Select(choices=[
                ('accepte', 'Accepter'),
                ('refuse', 'Refuser')
            ])
        }