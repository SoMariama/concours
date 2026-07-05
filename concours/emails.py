from django.core.mail import send_mail


def envoyer_email_confirmation_inscription(candidat):
    concours = candidat.concours

    lignes = [
        f"Bonjour {candidat.prenom} {candidat.nom},",
        "",
        f"Votre inscription au concours « {concours.nom} » ({concours.session}) a bien été enregistrée.",
        "",
        f"Matricule : {candidat.matricule}",
    ]

    if concours.date_epreuve:
        lignes.append(f"Date de l'épreuve : {concours.date_epreuve.strftime('%d/%m/%Y')}")
    if concours.heure_epreuve:
        lignes.append(f"Heure de convocation : {concours.heure_epreuve.strftime('%Hh%M')}")
    if concours.lieu_epreuve:
        lignes.append(f"Lieu de composition : {concours.lieu_epreuve}")
    if concours.niveau_requis:
        lignes.append(f"Niveau requis : {concours.niveau_requis}")

    lignes += [
        "",
        "Merci de vous présenter au moins 30 minutes avant l'heure de convocation, "
        "muni(e) d'une pièce d'identité et de votre matricule.",
        "",
        "Vous pourrez consulter vos résultats dès leur publication officielle sur la plateforme.",
        "",
        "Cordialement,",
        concours.institution,
    ]

    send_mail(
        subject=f"Confirmation d'inscription — {concours.nom}",
        message="\n".join(lignes),
        from_email=None,
        recipient_list=[candidat.user.email],
        fail_silently=True,
    )
