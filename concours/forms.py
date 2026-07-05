from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.models import User

from .models import Candidat, Concours, Epreuve, Note


class StyledFormMixin:
    """Ajoute automatiquement la classe CSS 'field' à tous les widgets."""

    def _appliquer_style(self):
        for field in self.fields.values():
            css = field.widget.attrs.get('class', '')
            field.widget.attrs['class'] = (css + ' field').strip()


class LoginForm(StyledFormMixin, AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['username'].widget.attrs['placeholder'] = "Nom d'utilisateur"
        self.fields['password'].widget.attrs['placeholder'] = "Mot de passe"
        self._appliquer_style()


class InscriptionCandidatForm(StyledFormMixin, forms.ModelForm):
    email = forms.EmailField(label="Adresse e-mail")
    username = forms.CharField(label="Nom d'utilisateur", max_length=150)
    password1 = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)
    password2 = forms.CharField(label="Confirmer le mot de passe", widget=forms.PasswordInput)

    confirmation_niveau = forms.BooleanField(
        label="Je certifie disposer du niveau requis pour ce concours",
        required=True,
        error_messages={'required': "Vous devez certifier disposer du niveau requis pour vous inscrire."},
    )

    class Meta:
        model = Candidat
        fields = [
            'nom', 'prenom', 'date_naissance', 'lieu_naissance', 'sexe',
            'telephone', 'region', 'diplome_obtenu', 'photo',
        ]
        widgets = {
            'date_naissance': forms.DateInput(attrs={'type': 'date'}),
        }
        labels = {
            'diplome_obtenu': 'Diplôme obtenu',
        }

    def __init__(self, *args, concours=None, **kwargs):
        super().__init__(*args, **kwargs)
        if concours is not None and concours.niveau_requis:
            self.fields['confirmation_niveau'].label = (
                f"Je certifie disposer du niveau requis pour ce concours "
                f"({concours.niveau_requis})"
            )
        self._appliquer_style()
        self.fields['confirmation_niveau'].widget.attrs['class'] = 'field-checkbox'

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("Ce nom d'utilisateur est déjà utilisé.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("Cette adresse e-mail est déjà utilisée.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned_data

    def save(self, concours, commit=True):
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1'],
            first_name=self.cleaned_data['prenom'],
            last_name=self.cleaned_data['nom'],
        )
        candidat = super().save(commit=False)
        candidat.user = user
        candidat.concours = concours
        if commit:
            candidat.save()
        return candidat


class NoteForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Note
        fields = ['valeur']
        widgets = {
            'valeur': forms.NumberInput(attrs={'step': '0.25', 'min': '0'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._appliquer_style()


class EpreuveForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Epreuve
        fields = ['nom', 'coefficient', 'note_max', 'ordre']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._appliquer_style()


class ConcoursForm(StyledFormMixin, forms.ModelForm):
    class Meta:
        model = Concours
        fields = [
            'nom', 'session', 'institution', 'description',
            'niveau_requis', 'date_debut_inscription', 'date_fin_inscription',
            'date_epreuve', 'heure_epreuve', 'lieu_epreuve',
            'date_publication_resultats', 'seuil_admission', 'places_disponibles',
            'statut',
        ]
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
            'date_debut_inscription': forms.DateInput(attrs={'type': 'date'}),
            'date_fin_inscription': forms.DateInput(attrs={'type': 'date'}),
            'date_epreuve': forms.DateInput(attrs={'type': 'date'}),
            'date_publication_resultats': forms.DateInput(attrs={'type': 'date'}),
            'heure_epreuve': forms.TimeInput(attrs={'type': 'time'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._appliquer_style()


class VerificationResultatForm(StyledFormMixin, forms.Form):
    matricule = forms.CharField(label="Matricule du candidat", max_length=20)
    date_naissance = forms.DateField(
        label="Date de naissance", widget=forms.DateInput(attrs={'type': 'date'})
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._appliquer_style()
