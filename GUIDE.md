# Guide

Purple Team Automation Lab sert son interface sur le port 8101. Démarrer avec **python app.py**. Arrêter avec Ctrl+C.

Lancer les tests avec **python -m unittest -v**. Le point d’entrée est **app.py**. Les projets dynamiques utilisent **base.py** pour le transport HTTP et le rendu HTML. La variable **PORT** permet de choisir le port avant le lancement.

## Conteneur facultatif

Construire avec **docker compose build** et démarrer avec **docker compose up**. L’adresse publiée est 127.0.0.1:8101. La construction nécessite l’image de base Python. Recette préparée pour validation ultérieure.
