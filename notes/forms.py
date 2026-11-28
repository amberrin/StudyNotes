from django import forms
from .models import Subject, Topic, Note, Flashcard


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        for field in self.fields.values():
            field.widget.attrs["class"] = "form-control"


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleFileField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput())
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if not data:
            return []

        files = data if isinstance(data, (list, tuple)) else [data]

        return [
            super(MultipleFileField, self).clean(item, initial)
            for item in files
        ]


class SubjectForm(StyledModelForm):
    title = forms.CharField(label="Название курса")

    class Meta:
        model = Subject
        fields = ["title"]


class TopicForm(StyledModelForm):
    class Meta:
        model = Topic
        fields = ["title", "difficulty"]


class NoteForm(StyledModelForm):
    images = MultipleFileField(
        label="Изображения",
        required=False
    )

    class Meta:
        model = Note
        fields = ["topic", "title", "content"]

        widgets = {
            "content": forms.Textarea(attrs={
                "rows": 12,
                "placeholder": "Запиши определения, формулы и важные мысли..."
            })
        }


class FlashcardForm(StyledModelForm):
    class Meta:
        model = Flashcard
        fields = [
            "topic",
            "question",
            "answer",
            "card_type",
            "option_1",
            "option_2",
            "option_3",
            "option_4",
            "correct_option",
        ]

        labels = {
            "card_type": "Тип карточки",
            "option_1": "Вариант 1",
            "option_2": "Вариант 2",
            "option_3": "Вариант 3",
            "option_4": "Вариант 4",
            "correct_option": "Правильный вариант",
        }

        widgets = {
            "question": forms.Textarea(attrs={"rows": 3}),
            "answer": forms.Textarea(attrs={"rows": 4}),
        }
    def clean(self):
        cleaned_data = super().clean()

        if cleaned_data.get("card_type") == Flashcard.CardType.TEST:
            options = [
                cleaned_data.get("option_1"),
                cleaned_data.get("option_2"),
                cleaned_data.get("option_3"),
                cleaned_data.get("option_4"),
            ]

            filled_options = [
                str(option).strip()
                for option in options
                if option and str(option).strip()
            ]

            correct = cleaned_data.get("correct_option")

            if len(filled_options) < 2:
                raise forms.ValidationError(
                    "Для тестовой карточки нужно минимум два варианта ответа."
                )

            if not correct:
                raise forms.ValidationError(
                    "Выбери правильный вариант ответа."
                )

            correct_field = f"option_{correct}"

            if not cleaned_data.get(correct_field):
                raise forms.ValidationError(
                    "Правильный вариант не должен быть пустым."
                )

        return cleaned_data