import datetime
import random

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from concours.models import Candidat, Concours, Epreuve, REGIONS_SENEGAL
from concours.views import recalculer_classement

PRENOMS = ['Awa', 'Moussa', 'Fatou', 'Mamadou', 'Aissatou', 'Ibrahima', 'Khady',
           'Cheikh', 'Astou', 'Ousmane', 'Bineta', 'Alioune', 'Ndeye', 'Serigne']
NOMS = ['Diop', 'Ndiaye', 'Fall', 'Sarr', 'Ba', 'Gueye', 'Sow', 'Diallo',
        'Cissé', 'Faye', 'Diagne', 'Thiam']


class Command(BaseCommand):
    help = "Crée un jeu de données de démonstration pour le système de gestion de concours."

    def handle(self, *args, **options):
        aujourdhui = timezone.now().date()

        if not User.objects.filter(username='sokhna').exists():
            User.objects.create_superuser('sokhna', 'sokhna@cat.edu.sn', 'Cat2026*')
            self.stdout.write(self.style.SUCCESS("Compte administrateur 'sokhna' créé."))
        else:
            self.stdout.write("Le compte administrateur 'sokhna' existe déjà.")

        concours, cree = Concours.objects.get_or_create(
            nom="Concours National d'Excellence Académique",
            session="Session 2026",
            defaults={
                'institution': "Autorité Nationale d'Organisation des Concours",
                'description': (
                    "Concours national destiné à évaluer et récompenser les meilleurs "
                    "candidats sur l'ensemble du territoire."
                ),
                'date_debut_inscription': aujourdhui - datetime.timedelta(days=20),
                'date_fin_inscription': aujourdhui + datetime.timedelta(days=30),
                'date_publication_resultats': aujourdhui + datetime.timedelta(days=45),
                'niveau_requis': "Baccalauréat toutes séries",
                'date_epreuve': aujourdhui + datetime.timedelta(days=35),
                'heure_epreuve': datetime.time(8, 0),
                'lieu_epreuve': "Lycée Blaise Diagne, Dakar",
                'seuil_admission': 10.00,
                'statut': 'OUVERT',
                'resultats_publies': False,
                'places_disponibles': 10,
            },
        )
        if cree:
            self.stdout.write(self.style.SUCCESS("Concours de démonstration créé."))

        if not concours.epreuves.exists():
            Epreuve.objects.bulk_create([
                Epreuve(concours=concours, nom='Culture Générale', coefficient=2, ordre=1),
                Epreuve(concours=concours, nom='Mathématiques', coefficient=3, ordre=2),
                Epreuve(concours=concours, nom='Langue Française', coefficient=2, ordre=3),
                Epreuve(concours=concours, nom='Entretien Oral', coefficient=1, ordre=4),
            ])
            self.stdout.write(self.style.SUCCESS("Épreuves créées."))

        epreuves = list(concours.epreuves.all())
        regions = [code for code, _ in REGIONS_SENEGAL]

        nb_candidats_crees = 0
        for i in range(1, 16):
            username = f"candidat{i:02d}"
            if User.objects.filter(username=username).exists():
                continue
            user = User.objects.create_user(
                username=username, email=f"{username}@exemple.sn", password='Candidat2026*',
                first_name=random.choice(PRENOMS), last_name=random.choice(NOMS),
            )
            candidat = Candidat.objects.create(
                user=user,
                concours=concours,
                nom=user.last_name,
                prenom=user.first_name,
                date_naissance=datetime.date(
                    random.randint(1998, 2006), random.randint(1, 12), random.randint(1, 28)
                ),
                lieu_naissance=random.choice(['Dakar', 'Thiès', 'Kaolack', 'Ziguinchor', 'Saint-Louis']),
                sexe=random.choice(['M', 'F']),
                telephone=f"7{random.randint(0,9)} {random.randint(100,999)} {random.randint(10,99)} {random.randint(10,99)}",
                region=random.choice(regions),
            )
            for epreuve in epreuves:
                candidat.notes.create(epreuve=epreuve, valeur=round(random.uniform(6, 19), 2))
            nb_candidats_crees += 1

        if nb_candidats_crees:
            self.stdout.write(self.style.SUCCESS(f"{nb_candidats_crees} candidat(s) de démonstration créé(s)."))

        recalculer_classement(concours)
        concours.resultats_publies = True
        concours.save()
        self.stdout.write(self.style.SUCCESS("Classement calculé et résultats publiés."))

        self.stdout.write(self.style.SUCCESS(
            "\nDonnées de démonstration prêtes !\n"
            "Administrateur : sokhna / Cat2026*\n"
            "Candidats démo : candidat01..candidat15 / Candidat2026*"
        ))
