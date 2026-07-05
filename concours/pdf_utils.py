from io import BytesIO

from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import (
    Frame, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle,
)

MAUVE_FONCE = colors.HexColor('#5b1a7a')
MAUVE_CLAIR = colors.HexColor('#9b4fc0')
OR_ACCENT = colors.HexColor('#f0b429')
GRIS = colors.HexColor('#374151')


def _dessiner_cadre(canvas, doc):
    canvas.saveState()
    largeur, hauteur = A4

    # bandeau supérieur dégradé simulé
    canvas.setFillColor(MAUVE_FONCE)
    canvas.rect(0, hauteur - 2.4 * cm, largeur, 2.4 * cm, fill=1, stroke=0)
    canvas.setFillColor(MAUVE_CLAIR)
    canvas.rect(0, hauteur - 2.5 * cm, largeur, 0.1 * cm, fill=1, stroke=0)

    # bordure décorative
    canvas.setStrokeColor(OR_ACCENT)
    canvas.setLineWidth(2)
    canvas.rect(1 * cm, 1 * cm, largeur - 2 * cm, hauteur - 2 * cm, fill=0, stroke=1)
    canvas.setStrokeColor(MAUVE_FONCE)
    canvas.setLineWidth(0.75)
    canvas.rect(1.15 * cm, 1.15 * cm, largeur - 2.3 * cm, hauteur - 2.3 * cm, fill=0, stroke=1)

    canvas.setFillColor(colors.white)
    canvas.setFont('Helvetica-Bold', 16)
    canvas.drawCentredString(largeur / 2, hauteur - 1.55 * cm, "ATTESTATION OFFICIELLE D'ADMISSION")

    # pied de page
    canvas.setFillColor(GRIS)
    canvas.setFont('Helvetica', 8)
    canvas.drawCentredString(
        largeur / 2, 1.4 * cm,
        "Document généré électroniquement — Système de Gestion de Concours et Résultats Officiels"
    )
    canvas.restoreState()


def generer_attestation_pdf(candidat, resultat):
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        topMargin=3.2 * cm, bottomMargin=2.5 * cm,
        leftMargin=2 * cm, rightMargin=2 * cm,
    )

    styles = getSampleStyleSheet()
    style_titre = ParagraphStyle(
        'TitreConcours', parent=styles['Heading2'], alignment=TA_CENTER,
        textColor=MAUVE_FONCE, fontSize=14, spaceAfter=4,
    )
    style_soustitre = ParagraphStyle(
        'SousTitre', parent=styles['Normal'], alignment=TA_CENTER,
        textColor=GRIS, fontSize=10, spaceAfter=18,
    )
    style_corps = ParagraphStyle(
        'Corps', parent=styles['Normal'], fontSize=11.5, leading=18,
        textColor=colors.black, spaceAfter=14,
    )
    style_mention = ParagraphStyle(
        'Mention', parent=styles['Normal'], alignment=TA_CENTER,
        fontSize=13, textColor=MAUVE_CLAIR, spaceBefore=10, spaceAfter=10,
    )
    style_code = ParagraphStyle(
        'Code', parent=styles['Normal'], alignment=TA_CENTER,
        fontSize=9, textColor=GRIS,
    )

    elements = []
    elements.append(Spacer(1, 0.4 * cm))
    elements.append(Paragraph(candidat.concours.institution, style_titre))
    elements.append(Paragraph(f"{candidat.concours.nom} — {candidat.concours.session}", style_soustitre))

    texte = (
        f"Nous soussignés, autorité organisatrice du concours susmentionné, attestons par la présente "
        f"que le candidat <b>{candidat.nom_complet}</b>, né(e) le "
        f"{candidat.date_naissance.strftime('%d/%m/%Y')} à {candidat.lieu_naissance}, "
        f"immatriculé(e) sous le numéro <b>{candidat.matricule}</b>, a pris part aux épreuves du concours "
        f"et a été déclaré(e) <b>ADMIS(E)</b> à l'issue des délibérations officielles."
    )
    elements.append(Paragraph(texte, style_corps))

    tableau_donnees = [
        ['Moyenne générale obtenue', f"{resultat.moyenne_generale} / 20"],
        ['Mention', resultat.mention],
        ['Rang au classement national', f"{resultat.rang}e"],
        ['Région', candidat.get_region_display()],
    ]
    tableau = Table(tableau_donnees, colWidths=[8 * cm, 7 * cm])
    tableau.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 0), (-1, -1), 11),
        ('TEXTCOLOR', (0, 0), (0, -1), MAUVE_FONCE),
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8f0fb')),
        ('BOX', (0, 0), (-1, -1), 0.75, MAUVE_CLAIR),
        ('INNERGRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5c9ee')),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
        ('LEFTPADDING', (0, 0), (-1, -1), 12),
    ]))
    elements.append(tableau)

    elements.append(Paragraph(f"Mention : {resultat.mention}", style_mention))

    elements.append(Spacer(1, 1 * cm))
    date_edition = timezone.now().strftime('%d/%m/%Y à %H:%M')
    elements.append(Paragraph(
        f"Fait le {date_edition}. Attestation à valeur officielle sous réserve de vérification.",
        style_code,
    ))
    elements.append(Paragraph(
        f"Code de vérification : <b>{resultat.code_verification}</b>",
        style_code,
    ))

    doc.build(elements, onFirstPage=_dessiner_cadre, onLaterPages=_dessiner_cadre)
    buffer.seek(0)
    return buffer
