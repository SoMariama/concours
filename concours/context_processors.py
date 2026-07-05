from .models import Concours


def site_context(request):
    return {
        'concours_actif': Concours.objects.filter(statut__in=['OUVERT', 'FERME', 'EN_COURS']).first(),
    }
