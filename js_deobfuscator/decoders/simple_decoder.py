"""
Décodeur simplifié pour JavaScript obfusqué
Spécialisé dans le décodage des patterns d'obfuscation courants
"""

import re
import binascii
from typing import List, Dict, Any, Optional
try:
    from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult
except ImportError:
    from .base import BaseDecoder, DecodingResult

class SimpleDecoder(BaseDecoder):
    """Décodeur simplifié pour les obfuscations JavaScript courantes"""
    
    def __init__(self):
        super().__init__("Simple_Decoder")
    
    def can_decode(self, content: str) -> bool:
        """Vérifie si le contenu peut être décodé par ce décodeur"""
        # Recherche de patterns spécifiques
        patterns = [
            r"var\s+\w+\s*=\s*\[['\"][0-9a-fA-F]{20,}['\"]",  # Tableaux hex
            r"function\s+\w{10,}\s*\(",  # Fonctions avec noms longs
            r"document\.write",  # Écriture dynamique
            r"unescape",  # Décodage d'URL
            r"String\.fromCharCode",  # Conversion en caractères
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE):
                matches += 1
        
        return matches >= 2 or self._has_escapes(content)
    
    def get_confidence(self, content: str) -> float:
        """Calcule le niveau de confiance pour ce décodeur"""
        if not self.can_decode(content):
            return 0.0
        
        confidence_factors = []
        
        # Facteur 1: Présence de tableaux hexadécimaux
        hex_arrays = re.findall(r"var\s+\w+\s*=\s*\[['\"][0-9a-fA-F]{20,}['\"]", content)
        confidence_factors.append(min(len(hex_arrays) / 2, 1.0))
        
        # Facteur 2: Fonctions obfusquées
        obfuscated_functions = re.findall(r"function\s+[a-zA-Z_$][a-zA-Z0-9_$]{10,}\s*\(", content)
        confidence_factors.append(min(len(obfuscated_functions) / 3, 1.0))
        
        # Facteur 3: Utilisation de document.write
        document_write = re.findall(r"document\.write", content, re.IGNORECASE)
        confidence_factors.append(min(len(document_write) / 2, 1.0))
        
        confidence = sum(confidence_factors) / len(confidence_factors)
        if self._has_escapes(content):
            confidence = max(confidence, 0.5)
        return confidence
    
    # Séquences \\xNN et \\uNNNN (un antislash déjà échappé n'en est pas une)
    ESCAPE_PATTERN = re.compile(r'(\\\\)|\\x([0-9a-fA-F]{2})|\\u([0-9a-fA-F]{4})')
    
    def _has_escapes(self, content: str) -> bool:
        """Vérifie la présence de séquences d'échappement \\xNN ou \\uNNNN"""
        return len(re.findall(r'\\x[0-9a-fA-F]{2}|\\u[0-9a-fA-F]{4}', content)) >= 3
    
    def _decode_escapes(self, content: str) -> str:
        """Remplace les séquences d'échappement par les caractères imprimables"""
        def replace(match):
            code = match.group(2) or match.group(3)
            if not code:
                return match.group(0)
            char = chr(int(code, 16))
            # Garder ce qui casserait la chaîne : guillemets, antislash, contrôles
            if not char.isprintable() or char in '"\'`\\':
                return match.group(0)
            return char
        
        return self.ESCAPE_PATTERN.sub(replace, content)
    
    def get_priority(self) -> int:
        """Priorité moyenne pour ce décodeur"""
        return 60
    
    def decode(self, content: str) -> DecodingResult:
        """Décode le contenu JavaScript obfusqué"""
        result = DecodingResult()
        
        try:
            # Vérifier si le contenu peut être décodé
            if not self.can_decode(content):
                result.error = "Le contenu ne semble pas utiliser d'obfuscation supportée"
                return result
            
            result.add_step("Analyse", "Analyse du contenu d'entrée")
            
            # Étape 1: Extraire les chaînes encodées
            has_escapes = self._has_escapes(content)
            if has_escapes:
                content = self._decode_escapes(content)
                result.add_step("Échappements", "Décodage des séquences \\xNN et \\uNNNN")
            encoded_strings = self._extract_encoded_strings(content)
            result.add_step("Extraction", f"Extraction de {len(encoded_strings)} chaînes encodées")
            
            # Étape 2: Décoder les chaînes
            if has_escapes and not encoded_strings:
                decoded_content = content
            else:
                decoded_content = self._decode_strings(encoded_strings, content)
            result.add_step("Décodage", "Décodage des chaînes extraites")
            
            # Étape 3: Nettoyer et formater
            cleaned_content = self._clean_content(decoded_content)
            result.add_step("Nettoyage", "Nettoyage et formatage du contenu")
            
            if cleaned_content and (has_escapes or len(cleaned_content) > 100):
                result.success = True
                result.decoded_content = cleaned_content
                result.metadata = {
                    'decoder_type': 'Simple',
                    'confidence': self.get_confidence(content),
                    'original_length': len(content),
                    'decoded_length': len(cleaned_content),
                    'encoded_strings_found': len(encoded_strings)
                }
            else:
                result.error = "Le décodage n'a pas produit de contenu valide"
        
        except Exception as e:
            result.error = f"Erreur lors du décodage: {str(e)}"
            self.logger.error(result.error)
        
        return result
    
    def _extract_encoded_strings(self, content: str) -> List[str]:
        """Extrait les chaînes encodées du contenu"""
        encoded_strings = []
        
        # Pattern 1: Chaînes hexadécimales dans des tableaux
        hex_pattern = r"['\"]([0-9a-fA-F]{20,})['\"]"
        hex_matches = re.findall(hex_pattern, content)
        encoded_strings.extend(hex_matches)
        
        # Pattern 2: Chaînes dans unescape()
        unescape_pattern = r"unescape\s*\(\s*['\"]([^'\"]+)['\"]"
        unescape_matches = re.findall(unescape_pattern, content)
        encoded_strings.extend(unescape_matches)
        
        # Pattern 3: Chaînes encodées en URL
        url_encoded_pattern = r"['\"]([%][0-9a-fA-F]{2}[%0-9a-fA-F%]{10,})['\"]"
        url_matches = re.findall(url_encoded_pattern, content)
        encoded_strings.extend(url_matches)
        
        self.logger.debug(f"Chaînes encodées trouvées: {len(encoded_strings)}")
        return encoded_strings
    
    def _decode_strings(self, encoded_strings: List[str], original_content: str) -> str:
        """Décode les chaînes extraites"""
        decoded_parts = []
        
        for encoded_string in encoded_strings:
            try:
                # Tentative de décodage hexadécimal
                if re.match(r"^[0-9a-fA-F]+$", encoded_string):
                    decoded = self._decode_hex_string(encoded_string)
                    if decoded:
                        decoded_parts.append(decoded)
                        continue
                
                # Tentative de décodage URL
                if '%' in encoded_string:
                    try:
                        import urllib.parse
                        decoded = urllib.parse.unquote(encoded_string)
                        if decoded != encoded_string:
                            decoded_parts.append(decoded)
                            continue
                    except:
                        pass
                
                # Si aucun décodage spécifique ne fonctionne, garder tel quel
                decoded_parts.append(encoded_string)
                
            except Exception as e:
                self.logger.warning(f"Erreur lors du décodage de {encoded_string[:20]}...: {e}")
        
        # Si on a des parties décodées, les combiner
        if decoded_parts:
            return '\n'.join(decoded_parts)
        
        # Sinon, essayer d'extraire le contenu des fonctions document.write
        return self._extract_document_write_content(original_content)
    
    def _decode_hex_string(self, hex_string: str) -> Optional[str]:
        """Décode une chaîne hexadécimale"""
        try:
            # Conversion directe
            decoded_bytes = bytes.fromhex(hex_string)
            decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
            
            if self._is_valid_content(decoded_string):
                return decoded_string
            
            # Essayer avec différentes clés XOR
            for key in range(1, 256):
                try:
                    xor_decoded = bytes(b ^ key for b in decoded_bytes)
                    xor_string = xor_decoded.decode('utf-8', errors='ignore')
                    
                    if self._is_valid_content(xor_string):
                        return xor_string
                except:
                    continue
            
        except Exception:
            pass
        
        return None
    
    def _is_valid_content(self, content: str) -> bool:
        """Vérifie si le contenu semble être du JavaScript/HTML valide"""
        if len(content) < 10:
            return False
        
        # Vérifications basiques
        valid_indicators = [
            'function', 'var', 'document', 'window', 'script', 'html',
            'div', 'span', 'class', 'id', 'style', 'href', 'src'
        ]
        
        content_lower = content.lower()
        indicator_count = sum(1 for indicator in valid_indicators if indicator in content_lower)
        
        # Le contenu doit contenir au moins quelques indicateurs valides
        return indicator_count >= 2
    
    def _extract_document_write_content(self, content: str) -> str:
        """Extrait le contenu des appels document.write"""
        write_pattern = r"document\.write\s*\(\s*['\"]([^'\"]*)['\"]"
        matches = re.findall(write_pattern, content, re.IGNORECASE | re.DOTALL)
        
        if matches:
            return '\n'.join(matches)
        
        # Si pas de document.write direct, chercher dans les chaînes concaténées
        concat_pattern = r"['\"]([^'\"]*(?:script|html|div|function)[^'\"]*)['\"]"
        concat_matches = re.findall(concat_pattern, content, re.IGNORECASE)
        
        if concat_matches:
            return '\n'.join(concat_matches)
        
        return content
    
    def _clean_content(self, content: str) -> str:
        """Nettoie et formate le contenu décodé"""
        if not content:
            return ""
        
        # Supprimer les caractères de contrôle
        cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', content)
        
        # Nettoyer les espaces multiples
        cleaned = re.sub(r'[ \t]+', ' ', cleaned)
        
        return cleaned.strip()

