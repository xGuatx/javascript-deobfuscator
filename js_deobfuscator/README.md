# JavaScript Deobfuscator

Un outil CLI modulaire et scalable pour décoder du JavaScript obfusqué dans des fichiers HTML.

## Fonctionnalités

- **Modulaire** : Architecture extensible avec des décodeurs spécialisés
- **Scalable** : Capable de traiter différents types d'obfuscation
- **CLI intuitif** : Interface en ligne de commande simple et puissante
- **Détection automatique** : Identification automatique des patterns d'obfuscation
- **Rapports détaillés** : Génération de rapports de décodage complets
- **Formats multiples** : Sortie en format brut, formaté ou minifié

## Prérequis

- Python 3.7+
- BeautifulSoup4 (installé automatiquement)

## Installation

```bash
# Cloner le projet
git clone <repository_url>
cd js_deobfuscator

# Installer les dépendances
pip install beautifulsoup4

# Rendre le script exécutable
chmod +x main.py
```

## Utilisation

### Utilisation basique

```bash
python main.py input.html
```

### Avec options avancées

```bash
# Sauvegarder dans un fichier
python main.py input.html -o output.js

# Mode verbeux avec rapport
python main.py input.html -v --report

# Format spécifique
python main.py input.html --format pretty

# Décodeur spécifique
python main.py input.html --decoder Simple_Decoder

# Timeout personnalisé
python main.py input.html --timeout 60
```

### Options disponibles

- `-o, --output` : Fichier de sortie (défaut: stdout)
- `-v, --verbose` : Mode verbeux avec logs détaillés
- `--format` : Format de sortie (raw, pretty, minified)
- `--decoder` : Décodeurs à utiliser (séparés par des virgules)
- `--timeout` : Timeout en secondes (défaut: 30)
- `--report` : Génère un rapport détaillé

## Architecture

```
js_deobfuscator/
├── main.py                 # Point d'entrée CLI
├── core/
│   ├── parser.py          # Analyseur HTML/JS
│   ├── decoder.py         # Moteur de décodage principal
│   └── utils.py           # Utilitaires communs
├── decoders/
│   ├── base.py            # Classe de base pour les décodeurs
│   ├── simple_decoder.py  # Décodeur pour obfuscations courantes
│   └── xor_decoder.py     # Décodeur XOR spécialisé
├── patterns/
│   └── detection.py       # Détection de patterns d'obfuscation
└── output/
    └── formatter.py       # Formatage de la sortie
```

## Décodeurs disponibles

### Simple_Decoder
- **Priorité** : 60
- **Spécialité** : Obfuscations JavaScript courantes
- **Patterns supportés** :
  - Tableaux de chaînes hexadécimales
  - Fonctions avec noms obfusqués
  - Utilisation de `document.write`
  - Encodage URL et séquences d'échappement

### XOR_Decoder
- **Priorité** : 80
- **Spécialité** : Chiffrement XOR complexe
- **Patterns supportés** :
  - Opérations XOR avec clés variables
  - Décodage multi-étapes
  - Utilisation de `TextDecoder` et `Uint8Array`

## Types d'obfuscation supportés

1. **Chaînes hexadécimales** : Décodage de chaînes encodées en hexadécimal
2. **Chiffrement XOR** : Déchiffrement avec clés variables
3. **Encodage URL** : Décodage des séquences `%XX`
4. **Concaténation de chaînes** : Reconstruction de code fragmenté
5. **Fonctions obfusquées** : Analyse de fonctions avec noms aléatoires
6. **Tableaux encodés** : Extraction et décodage de tableaux de données

## 📊 Exemple de sortie

```javascript
// Avant décodage (obfusqué)
var abBpdAutq_kkER=['27314127353127343127353027343b27353227353627303227344127343327344727343527353727343327343527343727314627303027344327343327353427343327353127343127353027343b27353227353627303027314727324627324327343427353727344727343127353627343b27344427344727303227343627363427303a27353127303b27354027324627324327353427343327353027303227353127313327314627353727344727343727353127343127343327353227343727303a27353127304727353127353727343027353127353627353027303a27313227304127353127304727344127343727344727343527353627343a27304627313327303b27303b27314027303227353427343327353027303227353627314627303527303527314027324627324327343427344427353027303a27343b27314627313227314027343b27314127353127313327304727344127343727344727343527353627343a27314027343b27304027304027303b27353627304027314627373127353627353027343b27344727343527304727343427353027344427344627363127343a27343327353027363127344427343627343727303a27353127313327304727343127343a27343327353027363127344427343627343727363327353627303a27343b27303b27304627353127304727353127353727343027353127353627353027303a27353127304727344127343727344727343527353627343a27304627313327304127313327303b27303b27314027324627324327343627344427343127353727344627343727344727353627304727353527353027343b27353627343727303a27353727344727343727353127343127343327353227343727303a27353627303b27303b27314027324627324327354627324627324327314127304427353127343127353027343b273532273536273147'];

// Après décodage (lisible)
function writeHTMLasJS(){
    document.write("<script language=\"javascript\">");
    document.write("// Code JavaScript décodé...");
    document.write("</script>");
}
```

## Détection automatique

L'outil détecte automatiquement les patterns d'obfuscation suivants :

- **Tableaux hexadécimaux** : `var arr = ['27314127353...']`
- **Fonctions obfusquées** : `function AbCdEfGhIjKlMnOp(){}`
- **Opérations XOR** : `variable ^ 0x123`
- **Encodage URL** : `%27%28%29`
- **Utilisation d'eval** : `eval(...)`, `Function(...)`

## Niveaux de confiance

Le système évalue la confiance pour chaque décodeur :

- **0.8-1.0** : Très haute confiance
- **0.6-0.8** : Haute confiance  
- **0.4-0.6** : Confiance moyenne
- **0.2-0.4** : Faible confiance
- **0.0-0.2** : Très faible confiance

## Extensibilité

### Ajouter un nouveau décodeur

1. Créer une classe héritant de `BaseDecoder`
2. Implémenter les méthodes requises :
   - `can_decode(content)` : Vérification de compatibilité
   - `decode(content)` : Logique de décodage
   - `get_confidence(content)` : Calcul de confiance

```python
from decoders.base import BaseDecoder, DecodingResult

class MonDecodeur(BaseDecoder):
    def __init__(self):
        super().__init__("Mon_Decodeur")
    
    def can_decode(self, content: str) -> bool:
        # Logique de détection
        return "pattern_specifique" in content
    
    def decode(self, content: str) -> DecodingResult:
        # Logique de décodage
        result = DecodingResult()
        # ... traitement ...
        return result
    
    def get_confidence(self, content: str) -> float:
        # Calcul de confiance
        return 0.8
```

3. Ajouter le décodeur au moteur dans `core/decoder.py`

## Dépannage

### Erreurs courantes

1. **ImportError** : Vérifier que BeautifulSoup4 est installé
2. **Timeout** : Augmenter la valeur avec `--timeout`
3. **Aucun décodeur trouvé** : Le contenu n'est peut-être pas obfusqué
4. **Décodage partiel** : Essayer différents décodeurs avec `--decoder`

### Logs de débogage

Utiliser le mode verbeux pour plus d'informations :

```bash
python main.py input.html -v
```

## Exemples d'utilisation

### Décodage simple
```bash
python main.py obfuscated.html
```

### Analyse complète avec rapport
```bash
python main.py obfuscated.html -o clean.js --report -v
```

### Décodeur spécifique
```bash
python main.py obfuscated.html --decoder Simple_Decoder
```

## Licence

Ce projet est sous licence MIT. Voir le fichier `LICENSE` pour plus de détails.

## Auteurs

- **Assistant** - Développement initial

## Remerciements

- BeautifulSoup4 pour le parsing HTML
- La communauté Python pour les outils et bibliothèques

