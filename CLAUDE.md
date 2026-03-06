# FeedPulse — Dashboard Feedback Client

## C'est quoi ?
Un POC de dashboard pour visualiser et collecter du feedback client.
Données fictives, pas de base de données, tout en mémoire.

## Stack
- Python + FastAPI (un seul fichier app.py)
- HTML inline avec Tailwind CSS CDN
- Déploiement sur Cloud Run (Dockerfile, port 8080)

## 3 écrans
1. Dashboard : 4 chiffres clés en haut (total feedbacks, score moyen /10, % positif, nombre à traiter), puis un graphique simple de répartition des sentiments
2. Feedbacks : tableau avec colonnes (ID, Client, Entreprise, Catégorie, Sentiment, Score, Statut) + un champ recherche pour filtrer
3. Collecter : formulaire (nom, email, entreprise, catégorie, note, commentaire) avec message de confirmation

## Données fictives
- 20 feedbacks pré-remplis
- Sentiments : Positif, Neutre, Négatif
- Statuts : Nouveau, En cours, Traité
- 5 catégories : UX, Performance, Support, Fonctionnalité, Tarification

## Fichiers attendus
- app.py (tout le code)
- requirements.txt
- Dockerfile
- cloudbuild.yaml avec :
  - deploy Cloud Run europe-west1 avec --allow-unauthenticated
  - options.logging: CLOUD_LOGGING_ONLY
  - NE PAS ajouter de step add-iam-policy-binding (le service account Cloud Build n'a pas les droits)