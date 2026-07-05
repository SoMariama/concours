from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.views import LoginView
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render

from .emails import envoyer_email_confirmation_inscription
from .forms import (
    ConcoursForm, EpreuveForm, InscriptionCandidatForm, LoginForm, NoteForm,
    VerificationResultatForm,
)
from .models import Candidat, Concours, Epreuve, Note, Resultat
from .pdf_utils import generer_attestation_pdf

est_staff = user_passes_test(lambda u: u.is_staff)


def accueil(request):
    concours_liste = Concours.objects.all()[:5]
    concours_vedette = concours_liste.first()
    return render(request, 'concours/accueil.html', {
        'concours_liste': concours_liste,
        'concours_vedette': concours_vedette,
    })


class ConnexionView(LoginView):
    template_name = 'concours/connexion.html'
    authentication_form = LoginForm
    redirect_authenticated_user = True


@login_required
def redirection_login(request):
    if request.user.is_staff:
        return redirect('concours:tableau_bord_admin')
    return redirect('concours:tableau_bord_candidat')


def inscription(request, concours_id):
    concours = get_object_or_404(Concours, pk=concours_id)
    if not concours.inscriptions_ouvertes:
        messages.error(request, "Les inscriptions pour ce concours ne sont pas ouvertes.")
        return redirect('concours:accueil')

    if request.method == 'POST':
        form = InscriptionCandidatForm(request.POST, request.FILES, concours=concours)
        if form.is_valid():
            with transaction.atomic():
                candidat = form.save(concours=concours)
            envoyer_email_confirmation_inscription(candidat)
            auth_login(request, candidat.user)
            return redirect('concours:inscription_succes', candidat_id=candidat.id)
    else:
        form = InscriptionCandidatForm(concours=concours)

    return render(request, 'concours/inscription.html', {'form': form, 'concours': concours})


@login_required
def inscription_succes(request, candidat_id):
    candidat = get_object_or_404(Candidat, pk=candidat_id, user=request.user)
    return render(request, 'concours/inscription_succes.html', {'candidat': candidat})


@login_required
def tableau_bord_candidat(request):
    candidat = get_object_or_404(Candidat, user=request.user)
    resultat = getattr(candidat, 'resultat', None)
    notes = candidat.notes.select_related('epreuve').all()
    resultats_visibles = candidat.concours.resultats_publies and resultat is not None
    return render(request, 'concours/tableau_bord_candidat.html', {
        'candidat': candidat,
        'notes': notes,
        'resultat': resultat,
        'resultats_visibles': resultats_visibles,
    })


@login_required
def mon_attestation(request):
    candidat = get_object_or_404(Candidat, user=request.user)
    resultat = getattr(candidat, 'resultat', None)
    if not (candidat.concours.resultats_publies and resultat and resultat.admis):
        messages.error(request, "Votre attestation n'est pas encore disponible.")
        return redirect('concours:tableau_bord_candidat')
    pdf_buffer = generer_attestation_pdf(candidat, resultat)
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="attestation_{candidat.matricule}.pdf"'
    return response


@est_staff
def tableau_bord_admin(request):
    concours_liste = Concours.objects.all()
    total_candidats = Candidat.objects.count()
    total_admis = Resultat.objects.filter(admis=True).count()
    total_concours_ouverts = Concours.objects.filter(statut='OUVERT').count()
    derniers_candidats = Candidat.objects.select_related('concours').order_by('-date_inscription')[:8]
    return render(request, 'concours/tableau_bord_admin.html', {
        'concours_liste': concours_liste,
        'total_candidats': total_candidats,
        'total_admis': total_admis,
        'total_concours_ouverts': total_concours_ouverts,
        'derniers_candidats': derniers_candidats,
    })


@est_staff
def liste_candidats(request):
    concours_liste = Concours.objects.all()
    candidats = Candidat.objects.select_related('concours', 'resultat').order_by('nom', 'prenom')

    concours_id = request.GET.get('concours')
    region = request.GET.get('region')
    recherche = request.GET.get('q')

    if concours_id:
        candidats = candidats.filter(concours_id=concours_id)
    if region:
        candidats = candidats.filter(region=region)
    if recherche:
        candidats = candidats.filter(nom__icontains=recherche) | candidats.filter(
            matricule__icontains=recherche
        )

    return render(request, 'concours/liste_candidats.html', {
        'candidats': candidats,
        'concours_liste': concours_liste,
        'filtre_concours': concours_id or '',
        'filtre_region': region or '',
        'recherche': recherche or '',
        'regions': Candidat._meta.get_field('region').choices,
    })


@est_staff
def detail_candidat(request, candidat_id):
    candidat = get_object_or_404(Candidat.objects.select_related('concours', 'resultat'), pk=candidat_id)
    notes = candidat.notes.select_related('epreuve').all()
    return render(request, 'concours/detail_candidat.html', {
        'candidat': candidat,
        'notes': notes,
    })


@est_staff
def saisie_notes(request, candidat_id):
    candidat = get_object_or_404(Candidat.objects.select_related('concours'), pk=candidat_id)
    epreuves = candidat.concours.epreuves.all()

    for epreuve in epreuves:
        Note.objects.get_or_create(candidat=candidat, epreuve=epreuve, defaults={'valeur': 0})

    notes = candidat.notes.select_related('epreuve').order_by('epreuve__ordre')

    if request.method == 'POST':
        formulaires = []
        valide = True
        for note in notes:
            form = NoteForm(request.POST, instance=note, prefix=str(note.id))
            formulaires.append((note.epreuve, form))
            if not form.is_valid():
                valide = False
        if valide:
            for _, form in formulaires:
                note = form.save(commit=False)
                note.saisie_par = request.user
                note.save()
            messages.success(request, "Notes enregistrées avec succès.")
            return redirect('concours:detail_candidat', candidat_id=candidat.id)
    else:
        formulaires = [
            (note.epreuve, NoteForm(instance=note, prefix=str(note.id))) for note in notes
        ]

    return render(request, 'concours/saisie_notes.html', {
        'candidat': candidat,
        'formulaires': formulaires,
    })


@est_staff
def creer_concours(request):
    concours_id = request.GET.get('modifier')
    instance = get_object_or_404(Concours, pk=concours_id) if concours_id else None

    if request.method == 'POST':
        instance_post_id = request.POST.get('concours_id')
        instance_post = get_object_or_404(Concours, pk=instance_post_id) if instance_post_id else None
        form = ConcoursForm(request.POST, instance=instance_post)
        if form.is_valid():
            concours = form.save()
            messages.success(request, "Concours enregistré avec succès.")
            return redirect('concours:tableau_bord_admin')
    else:
        form = ConcoursForm(instance=instance)

    return render(request, 'concours/creer_concours.html', {
        'form': form,
        'modification_en_cours': instance,
    })


@est_staff
def gestion_epreuves(request, concours_id):
    concours = get_object_or_404(Concours, pk=concours_id)
    epreuve_id = request.GET.get('modifier')
    instance = get_object_or_404(Epreuve, pk=epreuve_id, concours=concours) if epreuve_id else None

    if request.method == 'POST':
        instance_post_id = request.POST.get('epreuve_id')
        instance_post = (
            get_object_or_404(Epreuve, pk=instance_post_id, concours=concours)
            if instance_post_id else None
        )
        form = EpreuveForm(request.POST, instance=instance_post)
        if form.is_valid():
            epreuve = form.save(commit=False)
            epreuve.concours = concours
            epreuve.save()
            messages.success(request, "Épreuve enregistrée avec succès.")
            return redirect('concours:gestion_epreuves', concours_id=concours.id)
    else:
        form = EpreuveForm(instance=instance)

    return render(request, 'concours/gestion_epreuves.html', {
        'concours': concours,
        'epreuves': concours.epreuves.all(),
        'form': form,
        'modification_en_cours': instance,
    })


@est_staff
def supprimer_epreuve(request, concours_id, epreuve_id):
    epreuve = get_object_or_404(Epreuve, pk=epreuve_id, concours_id=concours_id)
    if request.method == 'POST':
        epreuve.delete()
        messages.success(request, "Épreuve supprimée.")
    return redirect('concours:gestion_epreuves', concours_id=concours_id)


def recalculer_classement(concours):
    resultats_calcules = []
    for candidat in concours.candidats.prefetch_related('notes__epreuve'):
        if not candidat.notes_completes:
            continue
        moyenne = candidat.calculer_moyenne()
        resultat, _ = Resultat.objects.get_or_create(
            candidat=candidat, defaults={'moyenne_generale': moyenne}
        )
        resultat.moyenne_generale = moyenne
        resultats_calcules.append(resultat)

    resultats_calcules.sort(key=lambda r: (-r.moyenne_generale, r.candidat.nom))

    for index, resultat in enumerate(resultats_calcules, start=1):
        resultat.rang = index
        resultat.admis = (
            resultat.moyenne_generale >= concours.seuil_admission
            and index <= concours.places_disponibles
        )
        resultat.save()

    return resultats_calcules


@est_staff
def classement(request, concours_id):
    concours = get_object_or_404(Concours, pk=concours_id)

    if request.method == 'POST':
        recalculer_classement(concours)
        messages.success(request, "Le classement a été recalculé.")
        return redirect('concours:classement', concours_id=concours.id)

    resultats = Resultat.objects.filter(candidat__concours=concours).select_related(
        'candidat'
    ).order_by('rang')

    return render(request, 'concours/classement.html', {
        'concours': concours,
        'resultats': resultats,
    })


@est_staff
def publier_resultats(request, concours_id):
    concours = get_object_or_404(Concours, pk=concours_id)
    concours.resultats_publies = not concours.resultats_publies
    concours.save()
    etat = "publiés" if concours.resultats_publies else "dépubliés"
    messages.success(request, f"Les résultats ont été {etat}.")
    return redirect('concours:classement', concours_id=concours.id)


@est_staff
def attestation_candidat_pdf(request, candidat_id):
    candidat = get_object_or_404(Candidat, pk=candidat_id)
    resultat = get_object_or_404(Resultat, candidat=candidat)
    pdf_buffer = generer_attestation_pdf(candidat, resultat)
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="attestation_{candidat.matricule}.pdf"'
    return response


def verifier_resultat(request):
    resultat = None
    candidat = None
    recherche_effectuee = False

    if request.method == 'POST':
        form = VerificationResultatForm(request.POST)
        recherche_effectuee = True
        if form.is_valid():
            try:
                candidat = Candidat.objects.select_related('concours', 'resultat').get(
                    matricule=form.cleaned_data['matricule'],
                    date_naissance=form.cleaned_data['date_naissance'],
                )
                if candidat.concours.resultats_publies:
                    resultat = getattr(candidat, 'resultat', None)
                else:
                    candidat = None
                    messages.info(request, "Les résultats de ce concours ne sont pas encore publiés.")
            except Candidat.DoesNotExist:
                messages.error(request, "Aucun candidat ne correspond à ces informations.")
    else:
        form = VerificationResultatForm()

    return render(request, 'concours/verifier_resultat.html', {
        'form': form,
        'candidat': candidat,
        'resultat': resultat,
        'recherche_effectuee': recherche_effectuee,
    })
