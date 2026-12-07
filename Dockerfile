# 1. Image de base : Python 3.11 version légère (slim)
FROM python:3.11-slim@sha256:7032841967d07aa3353905945dc186901c89b6b319c61425f4439f677a4a8a34

# Évite la création de fichiers .pyc et force l'affichage immédiat des logs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 2. Définir le dossier de travail dans le conteneur
WORKDIR /code

# 3. Copier le fichier des dépendances
COPY requirements.txt /code/requirements.txt

# 4. Installer les dépendances sans garder les fichiers d'installation en cache
RUN pip install --no-cache-dir --upgrade -r /code/requirements.txt

# 🛡️ Télécharger le modèle NLP requis par Presidio (Sécurité RGPD)
RUN python -m spacy download en_core_web_lg

# 5. Copier le reste du code dans le conteneur
COPY . /code

# 6. Sécurité : Création et passage sur un utilisateur système non-root
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /code
USER appuser

# 7. Exposer le port 8000 sur lequel tourne FastAPI
EXPOSE 8000

# 8. Commande par défaut pour démarrer Uvicorn quand le conteneur se lance
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]