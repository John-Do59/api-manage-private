# Simplon Manage App

![Simplon Manage API Banner](assets/banner.png)

## Description

> [!NOTE]
> **Projet Pédagogique** : Ce projet a été réalisé dans le cadre d'un apprentissage technique pour démontrer l'implémentation d'une API de gestion avec des fonctionnalités avancées (file d'attente, tests E2E, etc.). Il n'est pas destiné à une utilisation commerciale directe.

Solution complète de gestion pour un centre de formation Simplon, intégrant un backend FastAPI robuste et un frontend Next.js moderne. Cette application automatise le suivi des formations, la planification des sessions, et la gestion intelligente des inscriptions avec file d'attente automatique.

## Fonctionnalités Clés

- **Gestion des Sessions** : Planification complète avec capacité maximale.
- **Inscriptions Intelligentes** :
  - Système de **liste d'attente automatique** lorsque la capacité est atteinte.
  - Promotion automatique des étudiants en attente lors d'une désinscription.
- **Interface Moderne** : Dashboard dynamique avec indicateurs de performance (KPIs).
- **Pagination Standardisée** : Navigation fluide sur l'ensemble des données (étudiants, sessions, formations).
- **Validation stricte** : Typage complet avec Pydantic et Schémas TypeScript.

## Architecture

- **Backend** : FastAPI (Python) - Clean Architecture (Routes, Services, Modèles).
- **Frontend** : Next.js (React) - Design moderne, composants réutilisables, Tailwind CSS.
- **Base de données** : SQLite avec SQLAlchemy et migrations Alembic.

---

## Installation et Configuration

### 1. Backend

```bash
# Installation des dépendances
pip install -r requirements.txt

# Initialisation de la base de données
alembic upgrade head

# Lancement du serveur (Port 8000)
uvicorn app.main:app --reload
```

### 2. Frontend

```bash
cd frontend

# Installation des dépendances
npm install

# Lancement du serveur de développement (Port 3000)
npm run dev
```

---

## Tests et Qualité

### Tests Unitaires & Intégration (Backend)

```bash
python -m pytest tests/ -v
```

### Tests End-to-End (Playwright)

Le projet inclut une suite de tests E2E automatisée pour vérifier les flux critiques :

1. Assurez-vous que le Backend (8000) et le Frontend (3000) sont lancés.
2. Initialisez les données de test :

   ```bash
   export PYTHONPATH=$PYTHONPATH:. && python3 scripts/seed_e2e.py
   ```

3. Lancez les tests Playwright :

   ```bash
   cd frontend
   npx playwright test
   ```

---

## Arborescence

```text
.
├── app/                  # Backend FastAPI
├── frontend/             # Frontend Next.js
│   ├── src/              # Composants et logique React
│   └── tests/e2e/        # Tests Playwright
├── scripts/              # Scripts utilitaires (seeding, etc.)
├── alembic/              # Migrations de base de données
├── tests/                # Tests unitaires backend
└── README.md             # Documentation
```

## Documentation API

Une fois le backend lancé, accédez à la documentation interactive :

- Swagger UI : `http://127.0.0.1:8000/docs`
- Redoc : `http://127.0.0.1:8000/redoc`

## Licence

Ce projet est sous licence **MIT**. Voir le fichier [LICENSE](LICENSE) pour plus de détails.
