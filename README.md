# Application Exposition Photo

Application Android avec Python intégré pour calculer l’ouverture photo à partir d’une mesure de lumière EV ISO 100, d’un temps de pose et de compensations d’exposition. L’application fonctionne hors ligne. Une API FastAPI reste disponible pour les tests sur PC.

## Fonctionnement

L’application permet de saisir :

- la mesure de lumière en EV ISO 100, avec un point ou une virgule décimale ;
- la compensation de la chambre photo, de -3,0 à +2,0 EV par pas de 0,1 ;
- le filtre Multigrade : 00, 0, 1/2, 1, 1+1/2, 2, 2+1/2, 3, 3+1/2, 4, 4+1/2 ou 5 ;
- un temps de pose en plein stop, de 1/500 s à 4 s.

L’application Android exécute localement le fichier `api/app/exposure.py` via Chaquopy. Elle calcule la compensation totale et l’ouverture, puis arrondit cette dernière au tiers de stop le plus proche, sans connexion réseau.

## Formule de calcul

La compensation totale est :

```text
C = compensation de la chambre + compensation du filtre + offset_compensation
```

L’ouverture exacte est calculée avec :

```text
N = racine carrée de (t × 2^(EV - C))
```

Une compensation positive augmente donc l’exposition. Par exemple, à temps de pose égal, une compensation de +1 EV conduit à une ouverture plus grande d’un stop.

## Compensations des filtres et offset

Les compensations des filtres sont définies dans la table `FILTER_COMPENSATIONS_EV` du fichier `api/app/exposure.py`. Modifiez la valeur associée à chaque filtre dans ce programme Python. Recompilez ensuite l’application Android pour les utiliser sur le téléphone, ou redémarrez l’API pour les tests sur PC.

L’offset global se règle aussi en haut du fichier `api/app/exposure.py` avec la variable `offset_compensation`. Elle s’additionne à la compensation de la chambre et à celle du filtre. Utilisez un point décimal, par exemple `offset_compensation = 0.5` ou `offset_compensation = -0.3`.

## API Python pour les tests sur PC

Prérequis : Python 3.11 ou supérieur.

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

L’API reste accessible en local sur `http://127.0.0.1:8000`. Sa documentation interactive est disponible sur `http://127.0.0.1:8000/docs`.

Exemple de requête :

```bash
curl -X POST http://127.0.0.1:8000/calculate \
  -H 'Content-Type: application/json' \
  -d '{"ev":10.0,"exposure_time_seconds":0.008,"camera_compensation_ev":0.0,"filter_name":"2"}'
```

## Application Android hors ligne

Prérequis : Android Studio, JDK 17 et Android SDK 34.

L’application embarque Python 3.11 via Chaquopy et utilise directement `api/app/exposure.py`. Aucune URL d’API n’est nécessaire. L’Android minimal est API 24, avec les architectures `arm64-v8a` et `x86_64`.

Ouvrez le dossier `android/` dans Android Studio, puis compilez et installez l’application sur votre téléphone ou votre émulateur. Après installation, aucun serveur Python n’est nécessaire.

Compilation en ligne de commande :

```bash
cd android
./gradlew assembleDebug
```

Le fichier APK est alors généré dans `android/app/build/outputs/apk/debug/app-debug.apk`.

## Tests Python

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Structure du projet

```text
api/
  app/
    exposure.py       Calcul Python utilisé par l’API et l’application Android
    schemas.py        Validation des requêtes et réponses
    main.py           API FastAPI
  tests/              Tests unitaires et tests de l’API
android/
  app/src/main/       Application Android Kotlin avec Python intégré
  gradle/wrapper/     Wrapper Gradle
```
