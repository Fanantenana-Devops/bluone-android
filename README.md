#bluone-android
# BLUONE-ANDROID

**BLUONE-ANDROID** est un utilitaire hybride orienté suivi et gestion de la consommation de données mobiles, combinant une enveloppe Android (`MainActivity.java` / Gradle) et un module local Python/SQLite avec interface web et tableau de bord (`app.py`, `database.py`, `predictor.py`, `schema.sql`, `seed.py`).

## Fonctionnalités clés

- **Suivi de la consommation data :** enregistrement et structuration des données via SQLite (`schema.sql`, `database.py`) avec jeu de données initial (`seed.py`).
- **Prédiction et analyse d'usage :** estimation des tendances de consommation via `predictor.py`.
- **Tableau de bord web & PWA :** interface accessible via `app.py`, templates HTML (`base.html`, `dashboard.html`) et ressources statiques (`dashboard.js`, `manifest.json`, `sw.js`).
- **Intégration Android :** structure projet Gradle (`build.gradle`, `settings.gradle`, `gradle.properties`) et point d'entrée `app/src/main/java/mg/bluone/app/MainActivity.java`.

## Architecture du dépôt

```text
bluone-android/
├── app/
│   ├── build.gradle
│   └── src/main/
│       ├── AndroidManifest.xml
│       ├── java/mg/bluone/app/MainActivity.java
│       └── python/
│           ├── app.py
│           ├── database.py
│           ├── predictor.py
│           ├── schema.sql
│           ├── seed.py
│           ├── static/js/
│           │   ├── dashboard.js
│           │   ├── manifest.json
│           │   └── sw.js
│           └── templates/
│               ├── base.html
│               └── dashboard.html
├── build.gradle
├── gradle.properties
├── requirements.txt
└── settings.gradle
