# Architecture Modulaire par Année et Filière (v3)

Cette organisation sépare clairement les **modules communs** (`common/`) et les **modules spécifiques à chaque filière** (`streams/<filière>/`) :

```text
curriculum/
├── 1_as/                      # الصف العاشر (tronc commun)
│   └── common/<matière>/chapters/ch*.py
├── 2_as/                      # الصف الحادي عشر
│   ├── common/<matière>/chapters/ch*.py
│   └── streams/
│       ├── scientific/<matière>/chapters/ch*.py
│       ├── literary/<matière>/chapters/ch*.py
│       ├── entrepreneurship/<matière>/chapters/ch*.py
│       ├── sharia/<matière>/chapters/ch*.py
│       └── industrial/<matière>/chapters/ch*.py
└── 3_as/                      # الصف الثاني عشر (التوجيهي)
    ├── common/<matière>/chapters/ch*.py
    └── streams/
        ├── scientific/physics/chapters/ch01_quantite_mouvement.py
        ├── literary/...
        ├── entrepreneurship/...
        ├── sharia/...
        └── industrial/...
```

## Ajouter un chapitre
1. Si la matière est commune à toutes les filières de l'année : déposez `chXX_nom.py` dans `curriculum/<année>/common/<matière>/chapters/`.
2. Si la matière est propre à une filière : déposez `chXX_nom.py` dans `curriculum/<année>/streams/<filière>/<matière>/chapters/`.
3. Même principe pour les manifestes PWA dans `static/pwa/curriculum/`.

## Publication
Après avoir ajouté un chapitre (avec `id`, `order`, `title_ar`, `hub_page`), lancez `python3 tools/build_catalog.py`.
GitHub Actions le fait aussi à chaque push sur la branche `asatida`.
Les anciens `manifest.json` ne sont pas utilisés par la page : la source est `curriculum/`.
Sur Streamlit, ajoutez aussi les pages du chapitre dans `PAGES` (`pages/curriculum.py`).

## Où déposer un chapitre
- Contenu web (pages et données) : `static/pwa/curriculum/<année>/[common | streams/<filière>]/<matière>/chapters/chXX_nom/`
- Fiche du chapitre : `curriculum/<même chemin>/chapters/chXX_nom.py` (`hub_page` = chemin depuis `static/pwa/`)
- Les moteurs et styles communs restent dans `static/pwa/` ; depuis un dossier de chapitre, préfixez-les par `../../../../../../../` (`../../../../../../` pour `common/`).
- Pour le tableau de bord et le mode hors ligne, déclarez aussi le chapitre dans `static/pwa/app.js`.
