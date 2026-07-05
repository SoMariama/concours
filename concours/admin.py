from django.contrib import admin

from .models import Candidat, Concours, Epreuve, Note, Resultat


class EpreuveInline(admin.TabularInline):
    model = Epreuve
    extra = 1


@admin.register(Concours)
class ConcoursAdmin(admin.ModelAdmin):
    list_display = ('nom', 'session', 'statut', 'resultats_publies', 'nombre_candidats')
    list_filter = ('statut', 'resultats_publies')
    search_fields = ('nom', 'session')
    inlines = [EpreuveInline]


@admin.register(Epreuve)
class EpreuveAdmin(admin.ModelAdmin):
    list_display = ('nom', 'concours', 'coefficient', 'note_max', 'ordre')
    list_filter = ('concours',)


@admin.register(Candidat)
class CandidatAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'concours', 'region', 'date_inscription')
    list_filter = ('concours', 'region', 'sexe')
    search_fields = ('matricule', 'nom', 'prenom')


@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('candidat', 'epreuve', 'valeur', 'saisie_le')
    list_filter = ('epreuve__concours', 'epreuve')


@admin.register(Resultat)
class ResultatAdmin(admin.ModelAdmin):
    list_display = ('candidat', 'moyenne_generale', 'rang', 'mention', 'admis')
    list_filter = ('candidat__concours', 'admis', 'mention')
