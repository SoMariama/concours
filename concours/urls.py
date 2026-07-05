from django.contrib.auth.views import LogoutView
from django.urls import path

from . import views

app_name = 'concours'

urlpatterns = [
    path('', views.accueil, name='accueil'),
    path('connexion/', views.ConnexionView.as_view(), name='login'),
    path('deconnexion/', LogoutView.as_view(), name='logout'),
    path('redirection/', views.redirection_login, name='redirection_login'),

    path('inscription/<int:concours_id>/', views.inscription, name='inscription'),
    path('inscription/succes/<int:candidat_id>/', views.inscription_succes, name='inscription_succes'),

    path('espace-candidat/', views.tableau_bord_candidat, name='tableau_bord_candidat'),
    path('espace-candidat/attestation/', views.mon_attestation, name='mon_attestation'),

    path('administration/', views.tableau_bord_admin, name='tableau_bord_admin'),
    path('administration/candidats/', views.liste_candidats, name='liste_candidats'),
    path('administration/candidats/<int:candidat_id>/', views.detail_candidat, name='detail_candidat'),
    path('administration/candidats/<int:candidat_id>/notes/', views.saisie_notes, name='saisie_notes'),
    path(
        'administration/candidats/<int:candidat_id>/attestation/',
        views.attestation_candidat_pdf,
        name='attestation_candidat_pdf',
    ),
    path('administration/concours/nouveau/', views.creer_concours, name='creer_concours'),
    path('administration/concours/<int:concours_id>/epreuves/', views.gestion_epreuves, name='gestion_epreuves'),
    path(
        'administration/concours/<int:concours_id>/epreuves/<int:epreuve_id>/supprimer/',
        views.supprimer_epreuve,
        name='supprimer_epreuve',
    ),
    path('administration/concours/<int:concours_id>/classement/', views.classement, name='classement'),
    path(
        'administration/concours/<int:concours_id>/publier/',
        views.publier_resultats,
        name='publier_resultats',
    ),

    path('resultats/verifier/', views.verifier_resultat, name='verifier_resultat'),
]
