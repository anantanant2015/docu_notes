from django import forms

from .models import Note


class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ["title", "content", "note_type", "section_id", "position", "is_shared"]
        widgets = {
            "title": forms.TextInput(attrs={"class": "form-control", "placeholder": "Note title"}),
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 6,
                    "placeholder": "Write your note...",
                    "data-rich-editor": "true",
                }
            ),
            "note_type": forms.Select(attrs={"class": "form-select"}),
            "section_id": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "Section reference (optional)"}
            ),
            "position": forms.NumberInput(attrs={"class": "form-control", "min": 0}),
            "is_shared": forms.CheckboxInput(attrs={"class": "form-check-input"}),
        }
