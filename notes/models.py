from django.db import models


class Subject(models.Model):
    title = models.CharField(
        max_length=40,
        unique=True,
        verbose_name="Название предмета"
    )

    class Meta:
        ordering = ["title"]
        verbose_name = "Предмет"
        verbose_name_plural = "Предметы"

    def __str__(self):
        return self.title


class Topic(models.Model):

    class Difficulty(models.TextChoices):
        EASY = "easy", "Легко"
        MEDIUM = "medium", "Средне"
        HARD = "hard", "Сложно"

    subject = models.ForeignKey(
        Subject,
        on_delete=models.CASCADE,
        related_name="topics",
        verbose_name="Предмет"
    )

    title = models.CharField(
        max_length=80,
        verbose_name="Название темы"
    )

    difficulty = models.CharField(
        max_length=10,
        choices=Difficulty.choices,
        default=Difficulty.MEDIUM,
        verbose_name="Сложность"
    )

    class Meta:
        ordering = ["subject__title", "title"]
        constraints = [
            models.UniqueConstraint(
                fields=["subject", "title"],
                name="unique_topic_per_subject"
            )
        ]

    def __str__(self):
        return f"{self.subject}: {self.title}"


class Note(models.Model):
    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="notes",
        verbose_name="Тема"
    )

    title = models.CharField(max_length=100, verbose_name="Название")
    content = models.TextField(
        blank=True,
        null=True,
        verbose_name="Содержание"
    )

    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания"
    )

    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Последнее изменение"
    )

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Конспект"
        verbose_name_plural = "Конспекты"

    def __str__(self):
        return self.title


class NoteImage(models.Model):
    note = models.ForeignKey(
        Note,
        on_delete=models.CASCADE,
        related_name="images"
    )

    image = models.ImageField(upload_to="note_images/%Y/%m/")
    caption = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.caption or f"Изображение: {self.note.title}"


class Flashcard(models.Model):

    class CardType(models.TextChoices):
        STANDARD = "standard", "Обычная карточка"
        TEST = "test", "Тест с вариантами"

    topic = models.ForeignKey(
        Topic,
        on_delete=models.CASCADE,
        related_name="flashcards"
    )

    question = models.TextField(verbose_name="Вопрос")
    answer = models.TextField(verbose_name="Ответ")

    card_type = models.CharField(
        max_length=10,
        choices=CardType.choices,
        default=CardType.STANDARD,
        verbose_name="Тип карточки"
    )

    option_1 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Вариант 1"
    )

    option_2 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Вариант 2"
    )

    option_3 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Вариант 3"
    )

    option_4 = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Вариант 4"
    )

    correct_option = models.CharField(
        max_length=1,
        blank=True,
        choices=[
            ("1", "Вариант 1"),
            ("2", "Вариант 2"),
            ("3", "Вариант 3"),
            ("4", "Вариант 4"),
        ],
        verbose_name="Правильный вариант"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return self.question[:60]
