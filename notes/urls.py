
from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),

    # Конспекты
    path('note/add/', views.add_note, name='add_note'),
    path('note/<int:pk>/', views.note_detail, name='note_detail'),
    path('note/<int:pk>/edit/', views.edit_note, name='edit_note'),
    path('note/<int:pk>/delete/', views.delete_note, name='delete_note'),

    # Предметы
    path('subject/add/', views.add_subject, name='add_subject'),
    path('subject/<int:pk>/delete/', views.delete_subject, name='delete_subject'),

    # Темы
    path('course/<int:pk>/', views.course_detail, name='course_detail'),
    path('course/<int:subject_id>/topic/add/', views.add_topic, name='add_topic'),
    path('topic/<int:pk>/delete/', views.delete_topic, name='delete_topic'),

    # Карточки
    path('cards/', views.flashcard_list, name='flashcard_list'),
    path('cards/add/', views.add_flashcard, name='add_flashcard'),
    path('cards/<int:pk>/edit/', views.edit_flashcard, name='edit_flashcard'),
    path('cards/<int:pk>/delete/', views.delete_flashcard, name='delete_flashcard'),
]
