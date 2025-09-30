from django import forms
from .models import CastStroke, Canvas

class StrokeForm(forms.ModelForm):
    class Meta:
        model =CastStroke
        fields = ['color']
        widgets = {
            'color':
            forms.RadioSelect(choices=CastStroke.COLOR_CHOICES)
        }

class CanvasForm(forms.ModelForm):
    class Meta:
        model = Canvas
        fields = ['title', 'seed_hash']