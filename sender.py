# -*- coding: utf-8 -*-
"""
=============================================================
SCRIPT D'ENVOI AUTOMATIQUE DE CANDIDATURES (MODÈLE À PERSONNALISER)
Version : V4.0 — anti-spam (lien Drive, pas de PJ)
=============================================================
À FAIRE AVANT LA PREMIÈRE UTILISATION :
1. Remplir MOT_DE_PASSE_APP, CV_DRIVE_LINK, CANDIDAT, EMAIL_TEST
2. Adapter ENTREPRISES (nom, email, domaine, priorité 1–3)
3. Personnaliser les templates (dates de stage, texte, compétences)
4. Validation en 2 étapes Gmail + mot de passe d'application :
   https://myaccount.google.com/apppasswords
5. Lancer : python sender_v4_template.py
   → Un email de test part d'abord ; tapez "oui" pour la campagne.
=============================================================
"""

import smtplib
import ssl
import time
import random
import logging
import os
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.base import MIMEBase
from email import encoders
from email.utils import formatdate, make_msgid
from datetime import datetime

# ══════════════════════════════════════════════════════════
#  !! REMPLACE ICI PAR TON MOT DE PASSE D'APPLICATION GMAIL !!
# ══════════════════════════════════════════════════════════
MOT_DE_PASSE_APP = "xxxx xxxx xxxx xxxx"  # Mot de passe d'application Gmail (16 caractères)

# ══════════════════════════════════════════════════════════
#  LIEN GOOGLE DRIVE DU CV (pas de pièce jointe = moins de spam)
# ══════════════════════════════════════════════════════════
CV_DRIVE_LINK = "https://drive.google.com/file/d/VOTRE_ID_DE_FICHIER/view?usp=sharing"

# ══════════════════════════════════════════════════════════
#  INFOS CANDIDAT
# ══════════════════════════════════════════════════════════
CANDIDAT = {
    "nom_complet" : "Prénom NomDeFamille",
    "prenom"      : "Prénom",
    "nom"         : "NomDeFamille",  # utilisé dans les objets d'email
    "email"       : "votre.email@gmail.com",
    "telephone"   : "+212 XXX XXX XXX",
    "ecole"       : "Votre établissement",
    "filiere"     : "Votre filière / parcours",
    "cv_fichier"  : "CV_Nom.pdf",
}

SMTP_CONFIG = {
    "host"    : "smtp.gmail.com",
    "port"    : 465,
    "timeout" : 60,
}

# Délai entre chaque email (en secondes)
DELAI_MIN = 120  # 2 minutes
DELAI_MAX = 180  # 3 minutes

FICHIER_PROGRESSION = "progression_envois.txt"
EMAIL_TEST          = "email.test.verification@gmail.com"

MOIS_FR = {
    1:"janvier", 2:"février", 3:"mars", 4:"avril", 5:"mai", 6:"juin",
    7:"juillet", 8:"août", 9:"septembre", 10:"octobre", 11:"novembre", 12:"décembre"
}

# ══════════════════════════════════════════════════════════
#  ENTREPRISES — Remplir avec vos contacts (cat 1, 2 ou 3)
#  cat 0 = email récap (optionnel) : mettre le même email que CANDIDAT["email"]
# ══════════════════════════════════════════════════════════
ENTREPRISES = [
    {"nom": "Entreprise exemple — priorité 1", "email": "contact@exemple.ma", "domaine": "Informatique & Réseaux", "cat": 1},
    {"nom": "Entreprise exemple — priorité 2", "email": "rh@autre-exemple.ma", "domaine": "IT & Systèmes", "cat": 2},
    {"nom": "Entreprise exemple — priorité 3", "email": "hello@startup-exemple.ma", "domaine": "Développement Web", "cat": 3},
    # Récap de fin de campagne (même adresse que votre Gmail d'envoi) :
    {"nom": "CONFIRMATION — Récap campagne", "email": "votre.email@gmail.com", "domaine": "Confirmation", "cat": 0},
]

ENTREPRISES_REELLES = [e for e in ENTREPRISES if e["cat"] != 0]
EMAILS_SPECIAUX     = [e for e in ENTREPRISES if e["cat"] == 0]

NOMS_CAT = {
    1: "Cybersec/Réseaux",
    2: "IT & Systèmes",
    3: "Dev/Web",
}

# ════════════════════════════════════════════════════════════
#  GESTION DE LA PROGRESSION
# ════════════════════════════════════════════════════════════
def charger_progression():
    if not os.path.isfile(FICHIER_PROGRESSION):
        return set()
    with open(FICHIER_PROGRESSION, "r", encoding="utf-8") as f:
        return {ligne.strip() for ligne in f if ligne.strip()}

def marquer_envoye(email_dest):
    with open(FICHIER_PROGRESSION, "a", encoding="utf-8") as f:
        f.write(email_dest + "\n")

def reinitialiser_progression():
    if os.path.isfile(FICHIER_PROGRESSION):
        os.remove(FICHIER_PROGRESSION)

# ════════════════════════════════════════════════════════════
#  CONNEXION SMTP
# ════════════════════════════════════════════════════════════
def creer_connexion_smtp():
    ctx = ssl.create_default_context()
    srv = smtplib.SMTP_SSL(
        SMTP_CONFIG["host"],
        SMTP_CONFIG["port"],
        context=ctx,
        timeout=SMTP_CONFIG["timeout"]
    )
    srv.login(CANDIDAT["email"], MOT_DE_PASSE_APP)
    return srv

def tester_connexion(srv):
    try:
        srv.noop()
        return True
    except Exception:
        return False

# ════════════════════════════════════════════════════════════
#  CONSTRUCTION HTML — anti-spam
# ════════════════════════════════════════════════════════════
def construire_html(texte_brut):
    """Convertit le texte en HTML propre — lien Drive cliquable."""
    lignes = texte_brut.strip().split("\n")
    html_lignes = []
    for ligne in lignes:
        ligne_escaped = (ligne
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;"))
        # Rendre le lien Google Drive cliquable
        if CV_DRIVE_LINK in ligne:
            lien_html = (f'<a href="{CV_DRIVE_LINK}" style="color:#1a73e8;">'
                         f'Consulter mon CV (Google Drive)</a>')
            ligne_escaped = ligne_escaped.replace(CV_DRIVE_LINK, lien_html)
        if ligne_escaped.strip() == "":
            html_lignes.append("<br>")
        else:
            html_lignes.append(f"<span>{ligne_escaped}</span><br>")

    corps = "\n".join(html_lignes)
    return f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8">
</head>
<body style="font-family:Arial,sans-serif;font-size:14px;color:#222;line-height:1.6;max-width:650px;margin:0 auto;padding:20px;">
{corps}
</body>
</html>"""

# ════════════════════════════════════════════════════════════
#  TEMPLATES D'EMAILS — propres, sans formatting Markdown
# ════════════════════════════════════════════════════════════

def template_reseaux_cyber(e, c, df):
    """Priorité 1 — Cybersécurité & Réseaux (à personnaliser)"""
    objet = f"Candidature stage – {c['prenom']} {c['nom']} – {e['nom']}"
    texte = f"""Madame, Monsieur,

Je me permets de vous contacter dans le cadre de ma recherche de stage au sein de {e['nom']}.

Période souhaitée : [DATE DÉBUT] au [DATE FIN].

Je suis étudiant(e) en {c['filiere']} à {c['ecole']}. Votre activité dans le domaine {e['domaine']} correspond à mon parcours.

[Paragraphe : vos compétences, projets, certifications — à adapter.]

Mon CV est disponible via ce lien : {CV_DRIVE_LINK}

Je reste à votre disposition pour un entretien.

Cordialement,
{c['nom_complet']}
{c['telephone']}
{c['email']}"""
    return objet, texte


def template_it_systemes(e, c, df):
    """Priorité 2 — IT & Systèmes (à personnaliser)"""
    objet = f"Candidature stage IT – {c['prenom']} {c['nom']} – {e['nom']}"
    texte = f"""Madame, Monsieur,

Je vous contacte pour vous soumettre ma candidature à un stage au sein de {e['nom']}.

Période souhaitée : [DATE DÉBUT] au [DATE FIN].

Étudiant(e) en {c['filiere']} à {c['ecole']}, je souhaite mettre en pratique mes compétences dans le domaine {e['domaine']}.

[Liste de compétences / projets — à adapter.]

Mon CV est disponible via ce lien : {CV_DRIVE_LINK}

Cordialement,
{c['nom_complet']}
{c['telephone']}
{c['email']}"""
    return objet, texte


def template_dev_web(e, c, df):
    """Priorité 3 — Dev & Web (à personnaliser)"""
    objet = f"Candidature stage Dev – {c['prenom']} {c['nom']} – {e['nom']}"
    texte = f"""Madame, Monsieur,

Je vous adresse ma candidature pour un stage au sein de {e['nom']}.

Période souhaitée : [DATE DÉBUT] au [DATE FIN].

Étudiant(e) en {c['filiere']} à {c['ecole']}. Votre domaine ({e['domaine']}) m'intéresse.

[Compétences dev / stack / projets — à adapter.]

Mon CV est disponible via ce lien : {CV_DRIVE_LINK}

Cordialement,
{c['nom_complet']}
{c['telephone']}
{c['email']}"""
    return objet, texte


def template_confirmation(envoyes, echoues, c, df):
    nb    = len(ENTREPRISES_REELLES)
    objet = f"Récap candidatures – {len(envoyes)}/{nb} envoyés – {c['nom_complet']}"
    lignes_echecs = ""
    if echoues:
        lignes_echecs = "\nEmails echoues :\n"
        lignes_echecs += "\n".join(f"  - {nom} ({email})" for nom, email in echoues)
        lignes_echecs += "\n"
    texte = f"""Bonjour {c['prenom']},

Voici le récapitulatif de ta campagne de candidatures du {df}.

Emails envoyes  : {len(envoyes)} / {nb}
Emails echoues  : {len(echoues)}
{lignes_echecs}
Repartition :
  - Priorite 1 (Cybersec/Reseaux) : {sum(1 for e in ENTREPRISES_REELLES if e['cat']==1)} emails
  - Priorite 2 (IT & Systemes)    : {sum(1 for e in ENTREPRISES_REELLES if e['cat']==2)} emails
  - Priorite 3 (Dev/Web)          : {sum(1 for e in ENTREPRISES_REELLES if e['cat']==3)} emails

Prochaines etapes :
  1. Surveille tes emails 2-3 fois par jour.
  2. Reponds rapidement aux invitations d'entretien.
  3. Relance les entreprises sans reponse apres 10 jours.

Bonne chance !"""
    return objet, texte


def template_test(c, df):
    """Email de vérification avant envoi réel"""
    objet = f"Candidature stage – {c['prenom']} {c['nom']} – {c['filiere'][:40]}..."
    texte = f"""Madame, Monsieur,

Je vous adresse ma candidature pour un stage dans votre entreprise.

Période souhaitée : [DATE DÉBUT] au [DATE FIN].

Étudiant(e) en {c['filiere']} à {c['ecole']}.

[Texte court de test — personnalisez les templates ci-dessus pour la vraie campagne.]

Mon CV est disponible via ce lien : {CV_DRIVE_LINK}

Cordialement,
{c['nom_complet']}
{c['telephone']}
{c['email']}"""
    return objet, texte


TEMPLATES = {
    1: template_reseaux_cyber,
    2: template_it_systemes,
    3: template_dev_web,
}

# ════════════════════════════════════════════════════════════
#  CONSTRUCTION DU MESSAGE — CORRIGÉ ANTI-SPAM
# ════════════════════════════════════════════════════════════
def construire_email(entreprise, objet, texte):
    c   = CANDIDAT
    msg = MIMEMultipart("alternative")

    # ── En-têtes propres ──────────────────────────────────
    msg["From"]       = f"{c['prenom']} {c['nom']} <{c['email']}>"
    msg["To"]         = entreprise["email"]
    msg["Subject"]    = objet
    msg["Date"]       = formatdate(localtime=True)
    msg["Message-ID"] = make_msgid(domain="gmail.com")

    # ── Partie plain/text ─────────────────────────────────
    part_text = MIMEText(texte, "plain", "utf-8")
    msg.attach(part_text)

    # ── Partie HTML avec lien Drive cliquable ─────────────
    part_html = MIMEText(construire_html(texte), "html", "utf-8")
    msg.attach(part_html)

    # Pas de pièce jointe PDF — lien Google Drive dans le texte
    return msg

# ════════════════════════════════════════════════════════════
#  BOUCLE D'ENVOI PRINCIPALE
# ════════════════════════════════════════════════════════════
def lancer_envoi():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-8s  %(message)s",
        datefmt="%H:%M:%S",
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler("rapport_envois.log", encoding="utf-8"),
        ]
    )
    log = logging.getLogger()
    c   = CANDIDAT
    now = datetime.now()
    df  = f"{now.day} {MOIS_FR[now.month]} {now.year}"

    deja_envoyes = charger_progression()
    a_envoyer    = [e for e in ENTREPRISES_REELLES if e["email"] not in deja_envoyes]

    if deja_envoyes:
        log.info(f"  REPRISE : {len(deja_envoyes)} emails déjà envoyés, {len(a_envoyer)} restants.")

    log.info("=" * 65)
    log.info(f"  {c['nom_complet']} – Candidatures stage")
    log.info(f"  Total entreprises : {len(ENTREPRISES_REELLES)}")
    log.info(f"  A envoyer         : {len(a_envoyer)}")
    for k in range(1, 4):
        nb = sum(1 for e in a_envoyer if e["cat"] == k)
        if nb:
            log.info(f"    Priorité {k} [{NOMS_CAT[k]}] : {nb} emails")
    log.info("=" * 65)

    envoyes, echoues = [], []
    srv = None

    try:
        log.info("  Connexion SMTP en cours...")
        srv = creer_connexion_smtp()
        log.info("  Connexion SSL établie.\n")

        for i, ent in enumerate(a_envoyer, 1):
            cat_nom = NOMS_CAT.get(ent["cat"], "?")

            if not tester_connexion(srv):
                log.warning("  Connexion perdue, reconnexion...")
                try:
                    srv = creer_connexion_smtp()
                    log.info("  Reconnexion réussie.\n")
                except Exception as e_reconnect:
                    log.error(f"  Reconnexion échouée : {e_reconnect}")
                    break

            try:
                log.info(f"[{i:>2}/{len(a_envoyer)}] [{cat_nom}] {ent['nom']}")
                log.info(f"          → {ent['email']}")

                fn = TEMPLATES.get(ent["cat"], template_it_systemes)
                objet, texte = fn(ent, c, df)
                msg = construire_email(ent, objet, texte)

                srv.sendmail(c["email"], ent["email"], msg.as_string())
                marquer_envoye(ent["email"])
                envoyes.append(ent["nom"])
                log.info("          OK - ENVOYE\n")

            except smtplib.SMTPRecipientsRefused:
                log.warning(f"          ADRESSE INVALIDE : {ent['email']}\n")
                echoues.append((ent["nom"], ent["email"]))

            except smtplib.SMTPServerDisconnected:
                log.warning("          Déconnexion serveur, tentative de renvoi...")
                try:
                    srv = creer_connexion_smtp()
                    srv.sendmail(c["email"], ent["email"], msg.as_string())
                    marquer_envoye(ent["email"])
                    envoyes.append(ent["nom"])
                    log.info("          OK - ENVOYE après reconnexion\n")
                except Exception as e2:
                    log.error(f"          ECHEC : {e2}\n")
                    echoues.append((ent["nom"], ent["email"]))

            except Exception as err:
                log.error(f"          ECHEC : {err}\n")
                echoues.append((ent["nom"], ent["email"]))

            if i < len(a_envoyer):
                delai = random.randint(DELAI_MIN, DELAI_MAX)
                log.info(f"          Pause {delai}s avant le prochain email...")
                time.sleep(delai)

        # Email de confirmation
        for ent_special in EMAILS_SPECIAUX:
            log.info(f"[CONF] {ent_special['nom']} → {ent_special['email']}")
            try:
                if not tester_connexion(srv):
                    srv = creer_connexion_smtp()
                objet, texte = template_confirmation(envoyes, echoues, c, df)
                msg = construire_email(ent_special, objet, texte)
                srv.sendmail(c["email"], ent_special["email"], msg.as_string())
                log.info("       OK - ENVOYE\n")
            except Exception as e_spec:
                log.error(f"       ECHEC : {e_spec}\n")

    except smtplib.SMTPAuthenticationError:
        print("\n  ERREUR : Mot de passe d'application Gmail incorrect.")
        print("  → Va sur https://myaccount.google.com/apppasswords")
        print("  → Crée un mot de passe pour 'Messagerie'")
        print("  → Copie les 16 caractères dans MOT_DE_PASSE_APP\n")
        return

    except Exception as err:
        log.error(f"  Erreur connexion SMTP : {err}")
        return

    finally:
        if srv:
            try:
                srv.quit()
            except Exception:
                pass

    log.info("=" * 65)
    log.info(f"  ENVOYES : {len(envoyes)} / {len(a_envoyer)}")
    if echoues:
        log.info(f"  ECHOUES : {len(echoues)}")
        for nom, email_dest in echoues:
            log.info(f"    - {nom} ({email_dest})")
    log.info("  Log complet : rapport_envois.log")
    log.info("=" * 65)

# ════════════════════════════════════════════════════════════
#  POINT D'ENTRÉE
# ════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("\n" + "=" * 65)
    print(f"  {CANDIDAT['nom_complet']} – Candidatures stage")
    print(f"  {len(ENTREPRISES_REELLES)} entreprises")
    print(f"  + 1 EMAIL VERIFICATION  → {EMAIL_TEST}")
    print(f"  + 1 CONFIRMATION        → {CANDIDAT['email']}")
    print("=" * 65)

    # ── Vérifications préalables ──────────────────────────
    erreurs = []
    if len(MOT_DE_PASSE_APP.replace(" ", "")) != 16:
        erreurs.append(
            "→ Configure MOT_DE_PASSE_APP dans le script\n"
            "  (va sur https://myaccount.google.com/apppasswords)"
        )

    if erreurs:
        print("\n  CONFIGURATION INCOMPLÈTE :\n")
        for e in erreurs:
            print(f"  {e}\n")
        exit(1)

    deja_envoyes = charger_progression()
    a_envoyer    = [e for e in ENTREPRISES_REELLES if e["email"] not in deja_envoyes]

    print(f"\n  Expéditeur   : {CANDIDAT['email']}")
    print(f"  CV           : Lien Google Drive (pas de pièce jointe)")
    print(f"  Délai        : {DELAI_MIN}s à {DELAI_MAX}s entre chaque envoi")

    if deja_envoyes:
        print(f"\n  REPRISE : {len(deja_envoyes)} déjà envoyés, {len(a_envoyer)} restants")
        print(f"  (Supprime '{FICHIER_PROGRESSION}' pour repartir de zéro)")

    print(f"\n  Répartition des emails à envoyer :")
    for k in range(1, 4):
        nb = sum(1 for e in a_envoyer if e["cat"] == k)
        if nb:
            print(f"    Priorité {k} [{NOMS_CAT[k]}] : {nb} emails")

    duree_min = len(a_envoyer) * DELAI_MIN // 60
    duree_max = len(a_envoyer) * DELAI_MAX // 60
    print(f"\n  Durée estimée : {duree_min} à {duree_max} minutes")

    # ── ÉTAPE 1 : Email de vérification ───────────────────
    print("\n" + "─" * 65)
    print(f"  ÉTAPE 1 – Envoi de l'email de vérification vers : {EMAIL_TEST}")
    print("─" * 65)

    now    = datetime.now()
    df_test = f"{now.day} {MOIS_FR[now.month]} {now.year}"
    ent_test = {"nom": "VERIFICATION", "email": EMAIL_TEST, "cat": 1}

    try:
        ctx      = ssl.create_default_context()
        srv_test = smtplib.SMTP_SSL(
            SMTP_CONFIG["host"],
            SMTP_CONFIG["port"],
            context=ctx,
            timeout=SMTP_CONFIG["timeout"]
        )
        srv_test.login(CANDIDAT["email"], MOT_DE_PASSE_APP)

        objet_test, texte_test = template_test(CANDIDAT, df_test)
        msg_test = construire_email(ent_test, objet_test, texte_test)
        srv_test.sendmail(CANDIDAT["email"], EMAIL_TEST, msg_test.as_string())
        srv_test.quit()

        print(f"\n  OK – Email de vérification envoyé à {EMAIL_TEST} !")
        print(f"  → Ouvre ta boite {EMAIL_TEST} et vérifie :")
        print(f"     1. L'email est bien reçu (pas dans les spams)")
        print(f"     2. Le texte s'affiche correctement")
        print(f"     3. Le lien vers le CV (Google Drive) est cliquable")

    except smtplib.SMTPAuthenticationError:
        print("\n  ERREUR : Mot de passe d'application Gmail incorrect !")
        print("  → Va sur https://myaccount.google.com/apppasswords")
        exit(1)

    except Exception as err_test:
        print(f"\n  ECHEC envoi test : {err_test}")
        exit(1)

    # ── ÉTAPE 2 : Confirmation ────────────────────────────
    print("\n" + "─" * 65)
    print("  ÉTAPE 2 – Confirmation avant envoi aux entreprises")
    print("─" * 65)
    print(f"\n  Vérifie {EMAIL_TEST} maintenant, puis réponds ci-dessous.")

    rep = input("\n  L'email de vérification est OK ? Lancer l'envoi réel ? (oui/non) : ").strip().lower()

    if rep in ("oui", "o", "yes", "y"):
        if deja_envoyes:
            raz = input("  Repartir de zéro ? [oui/non] : ").strip().lower()
            if raz in ("oui", "o"):
                reinitialiser_progression()
                print("  Progression réinitialisée.\n")
        print("\n  Lancement de l'envoi aux entreprises...\n")
        lancer_envoi()
    else:
        print("\n  Envoi annulé. Corrige ce qui ne va pas puis relance le script.\n")