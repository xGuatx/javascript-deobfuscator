# Exemples d'utilisation du JavaScript Deobfuscator

## Exemple 1: Décodage basique

```bash
python main.py obfuscated_file.html
```

**Résultat:**
```javascript
// Code JavaScript décodé affiché dans la console
function myFunction() {
    document.write("Hello World");
    return true;
}
```

## Exemple 2: Sauvegarde dans un fichier

```bash
python main.py obfuscated_file.html -o decoded_output.js
```

**Fichier généré:** `decoded_output.js`

## Exemple 3: Mode verbeux avec rapport

```bash
python main.py obfuscated_file.html -v --report -o result.js
```

**Sortie console:**
```
2025-07-06 13:29:18,978 - INFO - Traitement du fichier: obfuscated_file.html
2025-07-06 13:29:18,979 - DEBUG - Contenu JavaScript direct détecté: 5129 caractères
2025-07-06 13:29:18,980 - INFO - Début du décodage...
2025-07-06 13:29:18,984 - INFO - Tentative avec Substitution_Decoder (confiance: 1.00)
2025-07-06 13:29:18,987 - INFO - Décodage réussi avec Substitution_Decoder en 0.01s
2025-07-06 13:29:18,987 - INFO - Décodage réussi!
2025-07-06 13:29:18,988 - INFO - Résultat sauvegardé dans: result.js
2025-07-06 13:29:18,988 - INFO - Rapport généré: result_report.txt
```

## Exemple 4: Utilisation d'un décodeur spécifique

```bash
python main.py obfuscated_file.html --decoder Substitution_Decoder
```

## Exemple 5: Format de sortie spécifique

```bash
# Format lisible (par défaut)
python main.py obfuscated_file.html --format pretty

# Format minifié
python main.py obfuscated_file.html --format minified

# Format brut (sans formatage)
python main.py obfuscated_file.html --format raw
```

## Exemple 6: Timeout personnalisé

```bash
python main.py large_obfuscated_file.html --timeout 60
```

## Types d'obfuscation supportés

### 1. Obfuscation par substitution
**Avant:**
```javascript
gsrtirue gawe vetuvr jurgtisr zav wgvipt httpw
```

**Après:**
```javascript
continue case return function var script https
```

### 2. Chaînes hexadécimales
**Avant:**
```javascript
var data = ['27314127353127343127353027343b27353227353627303227344127343327344727343527353727343327343527343727314627303027344327343327353427343327353127343127353027343b27353227353627303027314727324627324327343427353727344727343127353627343b27344427344727303227343627363427303a27353127303b27354027324627324327353427343327353027303227353127313327314627353727344727343727353127343127343327353227343727303a27353127304727353127353727343027353127353627353027303a27313227304127353127304727344127343727344727343527353627343a27304627313327303b27303b27314027303227353427343327353027303227353627314627303527303527314027324627324327343427344427353027303a27343b27314627313227314027343b27314127353127313327304727344127343727344727343527353627343a27314027343b27304027304027303b27353627304027314627373127353627353027343b27344727343527304727343427353027344427344627363127343a27343327353027363127344427343627343727303a27353127313327304727343127343a27343327353027363127344427343627343727363327353627303a27343b27303b27304627353127304727353127353727343027353127353627353027303a27353127304727344127343727344727343527353627343a27304627313327304127313327303b27303b27314027324627324327343627344427343127353727344627343727344727353627304727353527353027343b27353627343727303a27353727344727343727353127343127343327353227343727303a27353627303b27303b27314027324627324327354627324627324327314127304427353127343127353027343b273532273536273147'];
```

**Après:**
```javascript
var data = ['decoded_content_here'];
```

### 3. Fonctions obfusquées
**Avant:**
```javascript
function LqBVqcM_sF$KtxkglMDCAzQSoJ(a,b) {
    // Code obfusqué
}
```

**Après:**
```javascript
function decodedFunctionName(a,b) {
    // Code décodé
}
```

## Rapport de décodage

Le rapport généré contient:

```
============================================================
RAPPORT DE DÉCODAGE JAVASCRIPT
============================================================

INFORMATIONS GÉNÉRALES:
-------------------------
Décodeur utilisé: Substitution_Decoder
Niveau de confiance: 100.00%
Temps de décodage: 0.01s
Taille du contenu: 5129 caractères

ÉTAPES DE DÉCODAGE:
--------------------
1. ✓ Analyse
   Analyse du contenu d'entrée
2. ✓ Substitution
   Application de 15 substitutions
3. ✓ Nettoyage
   Nettoyage et formatage du contenu

RÉSULTAT:
----------
✓ Décodage réussi
Taille du contenu décodé: 5234 caractères

Aperçu du contenu décodé:
------------------------------
continue case var return function script https document...

============================================================
```

## Conseils d'utilisation

1. **Commencez toujours par le mode verbeux** pour voir quel décodeur est utilisé
2. **Utilisez --report** pour obtenir des détails sur le processus de décodage
3. **Si le décodage échoue**, essayez un décodeur spécifique avec --decoder
4. **Pour de gros fichiers**, augmentez le timeout avec --timeout
5. **Vérifiez toujours le résultat** pour vous assurer que le décodage est correct

## Dépannage

### Problème: "Aucun décodeur approprié trouvé"
**Solution:** Le contenu n'est peut-être pas obfusqué ou utilise un type d'obfuscation non supporté.

### Problème: "Timeout atteint"
**Solution:** Augmentez le timeout avec `--timeout 60` ou plus.

### Problème: Décodage partiel
**Solution:** Essayez différents décodeurs avec `--decoder` ou contactez le support pour ajouter un nouveau type d'obfuscation.

