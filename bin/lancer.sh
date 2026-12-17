chmod +x bin/lancer.sh
#!/bin/bash
# Lance l'appli avec Docker, en vérifiant d'abord que Docker est prêt

cd "$(dirname "$0")/.."    # se place à la racine du projet

# 1. Docker est-il installé ?
if ! command -v docker > /dev/null 2>&1; then
    echo "ERREUR : Docker n'est pas installé."
    echo "Installe Docker Desktop : https://www.docker.com/products/docker-desktop/"
    exit 1
fi

# 2. Docker Desktop est-il ouvert ?
if ! docker info > /dev/null 2>&1; then
    echo "ERREUR : Docker Desktop n'est pas lancé."
    echo "Ouvre Docker Desktop, attends qu'il soit prêt, puis relance ce script."
    exit 1
fi

# 3. Tout est prêt : on lance l'appli
echo "Docker est prêt. Lancement de l'appli..."
echo "Ouvre http://localhost:8501 dans ton navigateur (Ctrl+C pour arrêter)."

if ! docker compose up --build; then
    echo "ERREUR : l'appli n'a pas pu démarrer."
    echo "Regarde les messages au-dessus pour voir ce qui bloque."
    exit 1
fi
