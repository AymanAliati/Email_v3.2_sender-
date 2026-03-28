```
   _____ _____.___.  _____      _____    _______       _____  .____    .___   ________________.___  
  /  _  \\__  |   | /     \    /  _  \   \      \     /  _  \ |    |   |   | /  _  \__    ___/|   | 
 /  /_\  \/   |   |/  \ /  \  /  /_\  \  /   |   \   /  /_\  \|    |   |   |/  /_\  \|    |   |   | 
/    |    \____   /    Y    \/    |    \/    |    \ /    |    \    |___|   /    |    \    |   |   | 
\____|__  / ______\____|__  /\____|__  /\____|__  / \____|__  /_______ \___\____|__  /____|   |___| 
        \/\/              \/         \/         \/          \/        \/           \/               
___________              .__.__      _________                  .___                                
\_   _____/ _____ _____  |__|  |    /   _____/ ____   ____    __| _/___________                     
 |    __)_ /     \\__  \ |  |  |    \_____  \_/ __ \ /    \  / __ |/ __ \_  __ \                    
 |        \  Y Y  \/ __ \|  |  |__  /        \  ___/|   |  \/ /_/ \  ___/|  | \/                    
/_______  /__|_|  (____  /__|____/ /_______  /\___  >___|  /\____ |\___  >__|                       
        \/      \/     \/                  \/     \/     \/      \/    \/                           
                                                                                                
                                                                                                                                                                                              
```

# Envoi automatique de candidatures

Ce script Python envoie automatiquement des emails de candidature à une liste d'entreprises en utilisant Gmail SMTP. Il utilise un lien Google Drive pour partager ton CV au lieu d'une pièce jointe, afin de réduire les risques d'être pris pour du spam.

## Fichiers

- `sender.py` : script principal d'envoi des candidatures.
- `README.md` : documentation d'utilisation.
- `rapport_envois.log` : journal de l'exécution du script (créé automatiquement).
- `progression_envois.txt` : historique des emails déjà envoyés pour reprendre une campagne sans doublons.

## Avant de lancer

1. Ouvre `sender.py`.
2. Configure les variables globales :
   - `MOT_DE_PASSE_APP` : mot de passe d'application Gmail (16 caractères) créé via https://myaccount.google.com/apppasswords
   - `CV_DRIVE_LINK` : lien Google Drive public ou partagé vers ton CV.
   - `CANDIDAT` : tes informations personnelles (`nom_complet`, `prenom`, `nom`, `email`, `telephone`, `ecole`, `filiere`, `cv_fichier`).
   - `ENTREPRISES` : liste des entreprises, avec `nom`, `email`, `domaine` et `cat` (priorité 1, 2, 3 ou 0 pour email spécial de confirmation).
3. Vérifie ou adapte les templates de message (`template_reseaux_cyber`, `template_it_systemes`, `template_dev_web`).
4. Ajuste éventuellement les délais : `DELAI_MIN` et `DELAI_MAX`.
5. Modifie l'adresse de test `EMAIL_TEST` si nécessaire.

## Comment ça marche

Le script fonctionne en deux étapes :

1. Envoi d'un email de vérification à `EMAIL_TEST`.
2. Si tu confirmes, envoi automatique des emails aux entreprises listées dans `ENTREPRISES`.

Il ajoute un délai aléatoire entre chaque email pour limiter l'apparence de spam.

## Lancement

Exécute le script depuis un terminal :

```bash
python sender.py
```

Tu peux aussi lancer le script depuis un fichier shell si ton terminal le supporte :

```bash
./run.sh
```

Le script affiche des informations :

- nombre d'entreprises
- répartition par priorité
- durée estimée
- état de l'envoi de vérification

Tu devras confirmer l'envoi réel en répondant `oui`.

## Reprise d'une campagne

Si le script est interrompu ou relancé, il reprend automatiquement les envois en évitant les doublons grâce au fichier `progression_envois.txt`.

Pour repartir de zéro, supprime le fichier `progression_envois.txt` ou accepte la réinitialisation lors du lancement.

## Points importants

- Utilise un mot de passe d'application Gmail, pas ton mot de passe principal.
- Ne partage pas ton mot de passe dans des dépôts publics.
- Vérifie que l'email de test arrive bien dans la boîte de réception et que le lien Drive est cliquable.
- Personnalise le texte des templates avant d'envoyer aux entreprises.

## Structure du script

- `charger_progression()` / `marquer_envoye()` / `reinitialiser_progression()` : gestion de l'état d'envoi.
- `creer_connexion_smtp()` / `tester_connexion()` : connexion au serveur SMTP Gmail.
- `construire_html()` : convertit le texte en HTML avec un lien Drive cliquable.
- `construire_email()` : génère le message multipart (texte + HTML).
- `lancer_envoi()` : boucle principale d'envoi aux entreprises.
- `template_*()` : modèles de message par catégorie.

## Sécurité et limitations

- Ce script utilise Gmail SMTP avec SSL.
- Il n'envoie pas de pièces jointes PDF, uniquement un lien Google Drive.
- Les templates doivent être personnalisés pour chaque campagne.

---

Bonne campagne de candidature !
