
from django.contrib import messages
from django.db.models import Q
from django.shortcuts import render, get_object_or_404, redirect

from .models import Subject, Topic, Note, NoteImage, Flashcard
from .forms import NoteForm, SubjectForm, TopicForm, FlashcardForm


def index(request):
    subjects = Subject.objects.prefetch_related(
        'topics__notes'
    ).all()

    notes = Note.objects.select_related(
        'topic__subject'
    ).prefetch_related('images')

    search = request.GET.get('q', '').strip()
    subject_id = request.GET.get('subject', '')
    topic_id = request.GET.get('topic', '')
    sort = request.GET.get('sort', 'newest')

    if search:
        notes = notes.filter(
            Q(title__icontains=search) |
            Q(content__icontains=search) |
            Q(topic__title__icontains=search) |
            Q(topic__subject__title__icontains=search)
        )

    if subject_id:
        notes = notes.filter(topic__subject_id=subject_id)

    if topic_id:
        notes = notes.filter(topic_id=topic_id)

    if sort == 'oldest':
        notes = notes.order_by('created_at')
    elif sort == 'title':
        notes = notes.order_by('title')
    else:
        notes = notes.order_by('-created_at')

    context = {
        'subjects': subjects,
        'notes': notes,
        'topics': Topic.objects.select_related('subject'),
        'search': search,
        'selected_subject': subject_id,
        'selected_topic': topic_id,
        'ordering': sort,
        'note_count': Note.objects.count(),
        'card_count': Flashcard.objects.count(),
        'subject_count': Subject.objects.count(),
    }

    return render(request, 'notes/index.html', context)


def note_detail(request, pk):
    note = get_object_or_404(
        Note.objects.select_related(
            'topic__subject'
        ).prefetch_related('images'),
        pk=pk
    )

    return render(
        request,
        'notes/note_detail.html',
        {'note': note}
    )


def add_note(request):
    form = NoteForm(
    request.POST or None,
    request.FILES or None,
    initial={
        'topic': request.GET.get('topic')
    }
)

    if request.method == 'POST' and form.is_valid():
        note = form.save()

        for image in form.cleaned_data.get('images', []):
            NoteImage.objects.create(
                note=note,
                image=image
            )

        messages.success(request, 'Конспект успешно сохранён!')
        return redirect('note_detail', pk=note.pk)

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Новый конспект',
        'subtitle': 'Создай и сохрани свои знания',
        'submit': 'Сохранить конспект',
        'back': 'index',
    })


def edit_note(request, pk):
    note = get_object_or_404(Note, pk=pk)

    form = NoteForm(
        request.POST or None,
        request.FILES or None,
        instance=note
    )

    if request.method == 'POST' and form.is_valid():
        note = form.save()

        for image in form.cleaned_data.get('images', []):
            NoteImage.objects.create(
                note=note,
                image=image
            )

        messages.success(request, 'Конспект обновлён!')
        return redirect('note_detail', pk=note.pk)

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Редактирование конспекта',
        'subtitle': note.title,
        'submit': 'Сохранить изменения',
        'back': 'note_detail',
        'back_pk': note.pk,
    })


def add_subject(request):
    form = SubjectForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Предмет добавлен!')
        return redirect('index')

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Новый предмет',
        'subtitle': 'Создай категорию для конспектов',
        'submit': 'Добавить предмет',
        'back': 'index',
    })



def course_detail(request, pk):
    course = get_object_or_404(Subject, pk=pk)

    topics = course.topics.prefetch_related(
        'notes'
    ).all()

    return render(request, 'notes/course_detail.html', {
        'course': course,
        'topics': topics,
    })


def add_topic(request, subject_id):
    course = get_object_or_404(Subject, pk=subject_id)

    form = TopicForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        topic = form.save(commit=False)
        topic.subject = course
        topic.save()

        messages.success(request, 'Тема добавлена!')
        return redirect('course_detail', pk=course.pk)

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Новая тема',
        'subtitle': f'Курс: {course.title}',
        'submit': 'Создать тему',
        'back': 'course_detail',
        'back_pk': course.pk,
    })



def flashcard_list(request):
    cards = Flashcard.objects.select_related(
        'topic__subject'
    ).all()

    topic_id = request.GET.get('topic', '')

    if topic_id:
        cards = cards.filter(topic_id=topic_id)

    return render(request, 'notes/flashcards.html', {
        'cards': cards,
        'topics': Topic.objects.select_related('subject'),
        'selected_topic': topic_id,
    })


def add_flashcard(request):
    form = FlashcardForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Карточка создана!')
        return redirect('flashcard_list')

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Новая карточка',
        'subtitle': 'Добавь вопрос и правильный ответ',
        'submit': 'Создать карточку',
        'back': 'flashcard_list',
    })


def edit_flashcard(request, pk):
    card = get_object_or_404(Flashcard, pk=pk)
    form = FlashcardForm(request.POST or None, instance=card)

    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Карточка обновлена!')
        return redirect('flashcard_list')

    return render(request, 'notes/form_page.html', {
        'form': form,
        'title': 'Редактирование карточки',
        'subtitle': 'Измени вопрос или ответ',
        'submit': 'Сохранить',
        'back': 'flashcard_list',
    })


def delete_note(request, pk):
    note = get_object_or_404(Note, pk=pk)

    if request.method == 'POST':
        note.delete()
        messages.success(request, 'Конспект удалён!')
        return redirect('index')

    return render(request, 'notes/confirm_delete.html', {
        'object': note,
        'kind': 'конспект',
        'back_url': 'note_detail',
        'back_pk': pk,
    })


def delete_flashcard(request, pk):
    card = get_object_or_404(Flashcard, pk=pk)

    if request.method == 'POST':
        card.delete()
        messages.success(request, 'Карточка удалена!')
        return redirect('flashcard_list')

    return render(request, 'notes/confirm_delete.html', {
        'object': card,
        'kind': 'карточку',
        'back_url': 'flashcard_list',
    })


def delete_topic(request, pk):
    topic = get_object_or_404(Topic, pk=pk)

    if request.method == 'POST':
        topic.delete()
        messages.success(request, 'Тема удалена!')
        return redirect('index')

    return render(request, 'notes/confirm_delete.html', {
        'object': topic,
        'kind': 'тему',
        'back_url': 'index',
    })


def delete_subject(request, pk):
    subject = get_object_or_404(Subject, pk=pk)

    if request.method == 'POST':
        subject.delete()
        messages.success(request, 'Предмет удалён!')
        return redirect('index')

    return render(request, 'notes/confirm_delete.html', {
        'object': subject,
        'kind': 'предмет',
        'back_url': 'index',
    })
