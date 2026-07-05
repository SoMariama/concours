import random
import string

from django.conf import settings
from django.db import models
from django.utils import timezone

REGIONS_SENEGAL = [
    ('DAKAR', 'Dakar'),
    ('THIES', 'Thiès'),
    ('SAINT_LOUIS', 'Saint-Louis'),
    ('DIOURBEL', 'Diourbel'),
    ('LOUGA', 'Louga'),
    ('FATICK', 'Fatick'),
    ('KAOLACK', 'Kaolack'),
    ('KAFFRINE', 'Kaffrine'),
    ('TAMBACOUNDA', 'Tambacounda'),
    ('KEDOUGOU', 'Kédougou'),
    ('KOLDA', 'Kolda'),
    ('ZIGUINCHOR', 'Ziguinchor'),
    ('SEDHIOU', 'Sédhiou'),
    ('MATAM', 'Matam'),
]


def generer_matricule():
    annee = timezone.now().year
    suffixe = ''.join(random.choices(string.digits, k=6))
    return f"CNC-{annee}-{suffixe}"


class Concours(models.Model):
    STATUT_CHOICES = [
        ('OUVERT', 'Inscriptions ouvertes'),
        ('FERME', 'Inscriptions fermées'),
        ('EN_COURS', 'Épreuves en cours'),
        ('TERMINE', 'Terminé'),
    ]

    nom = models.CharField(max_length=200)
    session = models.CharField(max_length=20, help_text="Ex: Session 2026")
    institution = models.CharField(
        max_length=200, default="Autorité Nationale d'Organisation des Concours"
    )
    description = models.TextField(blank=True)
    date_debut_inscription = models.DateField()
    date_fin_inscription = models.DateField()
    date_publication_resultats = models.DateField(null=True, blank=True)
    niveau_requis = models.CharField(
        max_length=150, blank=True,
        help_text="Ex: Baccalauréat toutes séries, Licence en Gestion...",
    )
    date_epreuve = models.DateField(
        null=True, blank=True, help_text="Date à laquelle se déroulent les épreuves"
    )
    heure_epreuve = models.TimeField(
        null=True, blank=True, help_text="Heure de convocation des candidats"
    )
    lieu_epreuve = models.CharField(max_length=200, blank=True, help_text="Centre de composition")
    seuil_admission = models.DecimalField(max_digits=4, decimal_places=2, default=10.00)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='OUVERT')
    resultats_publies = models.BooleanField(default=False)
    places_disponibles = models.PositiveIntegerField(default=100)

    class Meta:
        verbose_name = "Concours"
        verbose_name_plural = "Concours"
        ordering = ['-date_debut_inscription']

    def __str__(self):
        return f"{self.nom} — {self.session}"

    @property
    def inscriptions_ouvertes(self):
        aujourdhui = timezone.now().date()
        return (
            self.statut == 'OUVERT'
            and self.date_debut_inscription <= aujourdhui <= self.date_fin_inscription
        )

    @property
    def nombre_candidats(self):
        return self.candidats.count()


class Epreuve(models.Model):
    concours = models.ForeignKey(Concours, on_delete=models.CASCADE, related_name='epreuves')
    nom = models.CharField(max_length=150)
    coefficient = models.PositiveSmallIntegerField(default=1)
    note_max = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    ordre = models.PositiveSmallIntegerField(default=0)

    class Meta:
        verbose_name = "Épreuve"
        verbose_name_plural = "Épreuves"
        ordering = ['ordre', 'nom']

    def __str__(self):
        return f"{self.nom} (coef. {self.coefficient})"


DIPLOMES_CHOICES = [
    ('BFEM', 'BFEM'),
    ('BAC', 'Baccalauréat'),
    ('BTS_DUT', 'BTS / DUT'),
    ('LICENCE', 'Licence'),
    ('MASTER', 'Master'),
    ('DOCTORAT', 'Doctorat'),
    ('AUTRE', 'Autre'),
]


class Candidat(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='candidat'
    )
    concours = models.ForeignKey(Concours, on_delete=models.CASCADE, related_name='candidats')
    matricule = models.CharField(max_length=20, unique=True, default=generer_matricule)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    lieu_naissance = models.CharField(max_length=150)
    sexe = models.CharField(max_length=1, choices=[('M', 'Masculin'), ('F', 'Féminin')])
    telephone = models.CharField(max_length=20)
    region = models.CharField(max_length=30, choices=REGIONS_SENEGAL, default='DAKAR')
    diplome_obtenu = models.CharField(
        max_length=20, choices=DIPLOMES_CHOICES, default='BAC',
        help_text="Diplôme le plus élevé obtenu par le candidat",
    )
    photo = models.ImageField(upload_to='candidats/photos/', blank=True, null=True)
    date_inscription = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Candidat"
        verbose_name_plural = "Candidats"
        ordering = ['nom', 'prenom']

    def __str__(self):
        return f"{self.nom} {self.prenom} ({self.matricule})"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    @property
    def notes_completes(self):
        nb_epreuves = self.concours.epreuves.count()
        nb_notes = self.notes.count()
        return nb_epreuves > 0 and nb_epreuves == nb_notes

    def calculer_moyenne(self):
        notes = self.notes.select_related('epreuve').all()
        total_points = sum(n.valeur * n.epreuve.coefficient for n in notes)
        total_coef = sum(n.epreuve.coefficient for n in notes)
        if total_coef == 0:
            return None
        return round(total_points / total_coef, 2)


class Note(models.Model):
    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='notes')
    epreuve = models.ForeignKey(Epreuve, on_delete=models.CASCADE, related_name='notes')
    valeur = models.DecimalField(max_digits=5, decimal_places=2)
    saisie_le = models.DateTimeField(auto_now=True)
    saisie_par = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True
    )

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        unique_together = ('candidat', 'epreuve')

    def __str__(self):
        return f"{self.candidat} - {self.epreuve}: {self.valeur}"


def mention_pour_moyenne(moyenne):
    if moyenne is None:
        return ''
    if moyenne >= 16:
        return 'Très Bien'
    if moyenne >= 14:
        return 'Bien'
    if moyenne >= 12:
        return 'Assez Bien'
    if moyenne >= 10:
        return 'Passable'
    return 'Ajourné'


class Resultat(models.Model):
    candidat = models.OneToOneField(Candidat, on_delete=models.CASCADE, related_name='resultat')
    moyenne_generale = models.DecimalField(max_digits=5, decimal_places=2)
    rang = models.PositiveIntegerField(null=True, blank=True)
    mention = models.CharField(max_length=20, blank=True)
    admis = models.BooleanField(default=False)
    code_verification = models.CharField(max_length=12, unique=True)
    calcule_le = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Résultat"
        verbose_name_plural = "Résultats"
        ordering = ['rang']

    def __str__(self):
        return f"{self.candidat} — {self.moyenne_generale}/20 (rang {self.rang})"

    def save(self, *args, **kwargs):
        if not self.code_verification:
            self.code_verification = ''.join(
                random.choices(string.ascii_uppercase + string.digits, k=10)
            )
        self.mention = mention_pour_moyenne(self.moyenne_generale)
        super().save(*args, **kwargs)
