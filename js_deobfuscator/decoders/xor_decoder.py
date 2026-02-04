"""
Décodeur XOR pour JavaScript obfusqué
Spécialisé dans le décodage des chaînes chiffrées avec XOR
"""

import re
import binascii
from typing import List, Dict, Any, Optional, Tuple
try:
    from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult, MultiStageDecoder
except ImportError:
    from .base import BaseDecoder, DecodingResult, MultiStageDecoder

class XORDecoder(MultiStageDecoder):
    """Décodeur spécialisé pour les obfuscations XOR"""
    
    def __init__(self):
        super().__init__("XOR_Decoder")
        
        # Configuration des étapes de décodage
        self.add_stage(self._extract_encoded_arrays, "Extraction des tableaux encodés")
        self.add_stage(self._extract_decoder_function, "Extraction de la fonction de décodage")
        self.add_stage(self._decode_xor_content, "Décodage XOR")
        self.add_stage(self._reconstruct_javascript, "Reconstruction du JavaScript")
    
    def can_decode(self, content: str) -> bool:
        """Vérifie si le contenu peut être décodé par ce décodeur XOR"""
        # Recherche de patterns spécifiques au XOR
        patterns = [
            r"var\s+\w+\s*=\s*\[['\"][0-9a-fA-F]{20,}['\"]",  # Tableaux hex
            r"function\s+\w+\s*\([^)]*\)\s*\{[^}]*XOR[^}]*\}",  # Fonctions XOR
            r"[a-zA-Z_$][a-zA-Z0-9_$]*\s*\^\s*[a-zA-Z_$][a-zA-Z0-9_$]*",  # Opérations XOR
            r"parseInt\s*\([^)]*,\s*16\s*\)",  # Parsing hexadécimal
            r"String\.fromCharCode",  # Conversion en caractères
            r"TextDecoder",  # Décodage de texte
            r"Uint8Array"  # Tableaux d'octets
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                matches += 1
        
        return matches >= 3  # Au moins 3 patterns doivent correspondre
    
    def get_confidence(self, content: str) -> float:
        """Calcule le niveau de confiance pour ce décodeur"""
        if not self.can_decode(content):
            return 0.0
        
        confidence_factors = []
        
        # Facteur 1: Présence de tableaux hexadécimaux
        hex_arrays = re.findall(r"var\s+\w+\s*=\s*\[['\"][0-9a-fA-F]{20,}['\"]", content)
        confidence_factors.append(min(len(hex_arrays) / 2, 1.0))
        
        # Facteur 2: Fonctions de décodage complexes
        complex_functions = re.findall(r"function\s+[a-zA-Z_$][a-zA-Z0-9_$]{10,}\s*\(", content)
        confidence_factors.append(min(len(complex_functions) / 3, 1.0))
        
        # Facteur 3: Opérations XOR
        xor_operations = re.findall(r"\^", content)
        confidence_factors.append(min(len(xor_operations) / 10, 1.0))
        
        # Facteur 4: Utilisation de parseInt avec base 16
        hex_parsing = re.findall(r"parseInt\s*\([^)]*,\s*16\s*\)", content)
        confidence_factors.append(min(len(hex_parsing) / 5, 1.0))
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def get_priority(self) -> int:
        """Priorité élevée pour les obfuscations XOR complexes"""
        return 80
    
    def _extract_encoded_arrays(self, content: str) -> str:
        """Étape 1: Extraction des tableaux de chaînes encodées"""
        self.logger.debug("Extraction des tableaux encodés")
        
        arrays = {}
        
        # Pattern pour extraire les tableaux avec des chaînes hexadécimales
        array_pattern = r"var\s+(\w+)\s*=\s*\[([^\]]+)\]"
        matches = re.finditer(array_pattern, content, re.DOTALL)
        
        for match in matches:
            var_name = match.group(1)
            array_content = match.group(2)
            
            # Extraire les éléments du tableau
            elements = re.findall(r"['\"]([^'\"]*)['\"]", array_content)
            
            # Vérifier si c'est un tableau de chaînes hexadécimales
            hex_elements = [elem for elem in elements if re.match(r"^[0-9a-fA-F]{10,}$", elem)]
            
            if len(hex_elements) > 0:
                arrays[var_name] = {
                    'elements': elements,
                    'hex_elements': hex_elements,
                    'total_count': len(elements),
                    'hex_count': len(hex_elements)
                }
                
                self.logger.debug(f"Tableau trouvé: {var_name} ({len(elements)} éléments, {len(hex_elements)} hex)")
        
        # Retourner le contenu original avec les métadonnées ajoutées
        return content
    
    def _extract_decoder_function(self, content: str) -> Dict[str, Any]:
        """Étape 2: Extraction de la fonction de décodage"""
        self.logger.debug("Extraction de la fonction de décodage")
        
        # Pattern pour trouver les fonctions de décodage
        decoder_patterns = [
            r"function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*parseInt[^}]*fromCharCode[^}]*\}",
            r"function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*TextDecoder[^}]*decode[^}]*\}",
            r"function\s+(\w+)\s*\([^)]*\)\s*\{[^}]*Uint8Array[^}]*map[^}]*\^[^}]*\}"
        ]
        
        decoder_functions = {}
        
        for pattern in decoder_patterns:
            matches = re.finditer(pattern, content, re.DOTALL)
            for match in matches:
                func_name = match.group(1)
                func_body = match.group(0)
                
                # Analyser la fonction pour extraire la logique de décodage
                decoder_info = self._analyze_decoder_function(func_body)
                
                if decoder_info:
                    decoder_functions[func_name] = decoder_info
                    self.logger.debug(f"Fonction de décodage trouvée: {func_name}")
        
        return {'decoder_functions': decoder_functions}
    
    def _analyze_decoder_function(self, func_body: str) -> Optional[Dict[str, Any]]:
        """Analyse une fonction de décodage pour extraire sa logique"""
        info = {
            'uses_xor': '\\^' in func_body,
            'uses_parseint': 'parseInt' in func_body,
            'uses_fromcharcode': 'fromCharCode' in func_body,
            'uses_textdecoder': 'TextDecoder' in func_body,
            'uses_uint8array': 'Uint8Array' in func_body
        }
        
        # Extraire la clé XOR si possible
        xor_key_pattern = r"(\w+)\s*\^\s*([0-9a-fA-Fx]+)"
        xor_matches = re.findall(xor_key_pattern, func_body)
        if xor_matches:
            info['xor_operations'] = xor_matches
        
        # Extraire les constantes numériques (potentielles clés)
        number_pattern = r"0x[0-9a-fA-F]+"
        numbers = re.findall(number_pattern, func_body)
        if numbers:
            info['hex_constants'] = numbers
        
        return info if any(info.values()) else None
    
    def _decode_xor_content(self, data: Dict[str, Any]) -> str:
        """Étape 3: Décodage XOR du contenu"""
        self.logger.debug("Décodage XOR du contenu")
        
        if 'arrays' not in data:
            raise ValueError("Aucun tableau encodé trouvé")
        
        decoded_strings = []
        
        for array_name, array_info in data['arrays'].items():
            hex_elements = array_info['hex_elements']
            
            for hex_string in hex_elements:
                try:
                    # Tentative de décodage avec différentes clés XOR
                    decoded = self._try_xor_decode(hex_string)
                    if decoded:
                        decoded_strings.append(decoded)
                        self.logger.debug(f"Chaîne décodée: {decoded[:50]}...")
                
                except Exception as e:
                    self.logger.warning(f"Erreur lors du décodage de {hex_string[:20]}...: {e}")
        
        return '\\n'.join(decoded_strings)
    
    def _try_xor_decode(self, hex_string: str) -> Optional[str]:
        """Tente de décoder une chaîne hexadécimale avec différentes clés XOR"""
        
        # Convertir la chaîne hex en bytes
        try:
            hex_bytes = bytes.fromhex(hex_string)
        except ValueError:
            return None
        
        # Essayer différentes clés XOR communes
        common_keys = [
            0x20, 0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27,  # Caractères imprimables
            0x30, 0x31, 0x32, 0x33, 0x34, 0x35, 0x36, 0x37,  # Chiffres
            0x41, 0x42, 0x43, 0x44, 0x45, 0x46, 0x47, 0x48,  # Lettres majuscules
            0x61, 0x62, 0x63, 0x64, 0x65, 0x66, 0x67, 0x68   # Lettres minuscules
        ]
        
        for key in common_keys:
            try:
                decoded_bytes = bytes(b ^ key for b in hex_bytes)
                decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
                
                # Vérifier si le résultat semble être du JavaScript valide
                if self._is_valid_javascript(decoded_string):
                    return decoded_string
                    
            except Exception:
                continue
        
        # Essayer avec une clé calculée dynamiquement
        return self._try_dynamic_xor_decode(hex_bytes)
    
    def _try_dynamic_xor_decode(self, hex_bytes: bytes) -> Optional[str]:
        """Tente un décodage XOR avec une clé calculée dynamiquement"""
        
        # Analyser les premiers bytes pour deviner la clé
        if len(hex_bytes) < 4:
            return None
        
        # Supposer que le début pourrait être du JavaScript commun
        common_starts = [b'var ', b'func', b'docu', b'wind', b'<scr', b'http']
        
        for start in common_starts:
            if len(start) <= len(hex_bytes):
                # Calculer la clé potentielle
                potential_key = hex_bytes[0] ^ start[0]
                
                try:
                    decoded_bytes = bytes(b ^ potential_key for b in hex_bytes)
                    decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
                    
                    if decoded_string.startswith(start.decode('utf-8')) and self._is_valid_javascript(decoded_string):
                        return decoded_string
                        
                except Exception:
                    continue
        
        return None
    
    def _is_valid_javascript(self, content: str) -> bool:
        """Vérifie si le contenu semble être du JavaScript valide"""
        if len(content) < 10:
            return False
        
        # Vérifications basiques
        js_keywords = ['var', 'function', 'if', 'for', 'while', 'return', 'document', 'window']
        js_chars = ['{', '}', '(', ')', ';', '=']
        
        keyword_count = sum(1 for keyword in js_keywords if keyword in content.lower())
        char_count = sum(1 for char in js_chars if char in content)
        
        # Le contenu doit contenir au moins quelques mots-clés et caractères JS
        return keyword_count >= 2 and char_count >= 5
    
    def _reconstruct_javascript(self, decoded_content: str) -> str:
        """Étape 4: Reconstruction du JavaScript final"""
        self.logger.debug("Reconstruction du JavaScript")
        
        # Nettoyer et formater le contenu décodé
        lines = decoded_content.split('\\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            if line and not line.startswith('//'):  # Ignorer les lignes vides et commentaires
                cleaned_lines.append(line)
        
        # Rejoindre les lignes et ajouter une indentation basique
        reconstructed = '\\n'.join(cleaned_lines)
        
        # Post-processing pour améliorer la lisibilité
        reconstructed = self._format_javascript(reconstructed)
        
        return reconstructed
    
    def _format_javascript(self, content: str) -> str:
        """Formate le JavaScript pour améliorer la lisibilité"""
        
        # Remplacements basiques pour améliorer la lisibilité
        replacements = [
            (r';([a-zA-Z])', r';\\n\\1'),  # Nouvelle ligne après ;
            (r'\{([a-zA-Z])', r'{\\n  \\1'),  # Nouvelle ligne après {
            (r'([a-zA-Z])\}', r'\\1\\n}'),  # Nouvelle ligne avant }
            (r'\\n\\s*\\n', r'\\n'),  # Supprimer les lignes vides multiples
        ]
        
        formatted = content
        for pattern, replacement in replacements:
            formatted = re.sub(pattern, replacement, formatted)
        
        return formatted
    
    def decode(self, content: str) -> DecodingResult:
        """Décode le contenu JavaScript obfusqué avec XOR"""
        result = DecodingResult()
        
        try:
            # Vérifier si le contenu peut être décodé
            if not self.can_decode(content):
                result.error = "Le contenu ne semble pas utiliser d'obfuscation XOR"
                return result
            
            # Appliquer le décodage multi-étapes
            stage_result = super().decode(content)
            
            if stage_result.success:
                result.success = True
                result.decoded_content = stage_result.decoded_content
                result.steps = stage_result.steps
                result.metadata = stage_result.metadata
                result.metadata['decoder_type'] = 'XOR'
                result.metadata['confidence'] = self.get_confidence(content)
            else:
                result.error = stage_result.error
                result.steps = stage_result.steps
        
        except Exception as e:
            result.error = f"Erreur lors du décodage XOR: {str(e)}"
            self.logger.error(result.error)
        
        return result

