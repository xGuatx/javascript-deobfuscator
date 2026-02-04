"""
Décodeur avancé pour JavaScript obfusqué avec fonctions de décodage complexes
Spécialisé dans le décodage des obfuscations avec tableaux hex et fonctions de décodage
"""

import re
import binascii
import math
from typing import List, Dict, Any, Optional, Tuple
try:
    from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult
except ImportError:
    from .base import BaseDecoder, DecodingResult

class AdvancedDecoder(BaseDecoder):
    """Décodeur avancé pour les obfuscations JavaScript complexes"""
    
    def __init__(self):
        super().__init__("Advanced_Decoder")
    
    def can_decode(self, content: str) -> bool:
        """Vérifie si le contenu peut être décodé par ce décodeur"""
        # Recherche de patterns spécifiques à ce type d'obfuscation
        patterns = [
            r"var\s+\w+\s*=\s*\[['\"][0-9a-fA-F]{100,}['\"]",  # Très longues chaînes hex
            r"function\s+\w{15,}\s*\([^)]*\)\s*\{[^}]*parseInt[^}]*fromCharCode[^}]*\}",  # Fonction de décodage
            r"function\s+\w+\s*\([^)]*\)\s*\{[^}]*TextDecoder[^}]*decode[^}]*\}",  # TextDecoder
            r"document\.write\s*\(\s*unescape\s*\(",  # document.write avec unescape
            r"\w+\s*\^\s*\w+",  # Opérations XOR
        ]
        
        matches = 0
        for pattern in patterns:
            if re.search(pattern, content, re.IGNORECASE | re.DOTALL):
                matches += 1
        
        return matches >= 3
    
    def get_confidence(self, content: str) -> float:
        """Calcule le niveau de confiance pour ce décodeur"""
        if not self.can_decode(content):
            return 0.0
        
        confidence_factors = []
        
        # Facteur 1: Présence de très longues chaînes hexadécimales
        long_hex = re.findall(r"['\"]([0-9a-fA-F]{100,})['\"]", content)
        confidence_factors.append(min(len(long_hex) / 1, 1.0))
        
        # Facteur 2: Fonction de décodage complexe avec noms obfusqués
        complex_functions = re.findall(r"function\s+[a-zA-Z_$][a-zA-Z0-9_$]{15,}\s*\([^)]*\)\s*\{[^}]{100,}\}", content, re.DOTALL)
        confidence_factors.append(min(len(complex_functions) / 2, 1.0))
        
        # Facteur 3: Utilisation de TextDecoder et Uint8Array
        decoder_usage = len(re.findall(r"TextDecoder|Uint8Array", content))
        confidence_factors.append(min(decoder_usage / 3, 1.0))
        
        # Facteur 4: Pattern spécifique de cette obfuscation
        specific_pattern = re.search(r"var\s+\w+\s*=\s*function\s*\(\s*\w+\s*,\s*\w+\s*\)", content)
        confidence_factors.append(1.0 if specific_pattern else 0.0)
        
        return sum(confidence_factors) / len(confidence_factors)
    
    def get_priority(self) -> int:
        """Priorité très élevée pour ce type d'obfuscation spécifique"""
        return 90
    
    def decode(self, content: str) -> DecodingResult:
        """Décode le contenu JavaScript obfusqué"""
        result = DecodingResult()
        
        try:
            # Vérifier si le contenu peut être décodé
            if not self.can_decode(content):
                result.error = "Le contenu ne semble pas utiliser ce type d'obfuscation"
                return result
            
            result.add_step("Analyse", "Analyse du contenu d'entrée")
            
            # Étape 1: Extraire le tableau de chaînes encodées
            encoded_array = self._extract_main_array(content)
            if not encoded_array:
                result.error = "Impossible d'extraire le tableau principal"
                return result
            
            result.add_step("Extraction", f"Extraction du tableau avec {len(encoded_array)} éléments")
            
            # Étape 2: Extraire la fonction de décodage
            decoder_function = self._extract_decoder_function(content)
            if not decoder_function:
                result.error = "Impossible d'extraire la fonction de décodage"
                return result
            
            result.add_step("Fonction", "Extraction de la fonction de décodage")
            
            # Étape 3: Analyser la logique de décodage
            decode_logic = self._analyze_decode_logic(decoder_function)
            result.add_step("Logique", "Analyse de la logique de décodage")
            
            # Étape 4: Décoder les chaînes
            decoded_strings = self._decode_with_logic(encoded_array, decode_logic)
            result.add_step("Décodage", f"Décodage de {len(decoded_strings)} chaînes")
            
            # Étape 5: Reconstruire le JavaScript
            final_js = self._reconstruct_javascript(decoded_strings, content)
            result.add_step("Reconstruction", "Reconstruction du JavaScript final")
            
            if final_js and len(final_js) > 100:
                result.success = True
                result.decoded_content = final_js
                result.metadata = {
                    'decoder_type': 'Advanced',
                    'confidence': self.get_confidence(content),
                    'original_length': len(content),
                    'decoded_length': len(final_js),
                    'array_elements': len(encoded_array),
                    'decoded_strings': len(decoded_strings)
                }
            else:
                result.error = "Le décodage n'a pas produit de contenu valide"
        
        except Exception as e:
            result.error = f"Erreur lors du décodage avancé: {str(e)}"
            self.logger.error(result.error)
        
        return result
    
    def _extract_main_array(self, content: str) -> List[str]:
        """Extrait le tableau principal de chaînes encodées"""
        # Pattern pour trouver le tableau principal avec de très longues chaînes
        array_pattern = r"var\s+(\w+)\s*=\s*\[([^\]]+)\]"
        matches = re.finditer(array_pattern, content, re.DOTALL)
        
        for match in matches:
            var_name = match.group(1)
            array_content = match.group(2)
            
            # Extraire les éléments du tableau
            elements = re.findall(r"['\"]([^'\"]*)['\"]", array_content)
            
            # Vérifier si c'est le tableau principal (avec de très longues chaînes hex)
            long_hex_count = sum(1 for elem in elements if len(elem) > 50 and re.match(r"^[0-9a-fA-F]+$", elem))
            
            if long_hex_count > 0 and len(elements) > 5:
                self.logger.debug(f"Tableau principal trouvé: {var_name} ({len(elements)} éléments)")
                return elements
        
        return []
    
    def _extract_decoder_function(self, content: str) -> Optional[str]:
        """Extrait la fonction de décodage principale"""
        # Pattern pour trouver la fonction de décodage complexe
        function_patterns = [
            r"function\s+(\w{15,})\s*\([^)]*\)\s*\{[^}]*TextDecoder[^}]*decode[^}]*\}",
            r"function\s+(\w{15,})\s*\([^)]*\)\s*\{[^}]*parseInt[^}]*fromCharCode[^}]*\}",
            r"function\s+(\w{15,})\s*\([^)]*\)\s*\{[^}]*Uint8Array[^}]*map[^}]*\^[^}]*\}"
        ]
        
        for pattern in function_patterns:
            matches = re.finditer(pattern, content, re.DOTALL)
            for match in matches:
                func_name = match.group(1)
                
                # Extraire le corps complet de la fonction
                start_pos = match.start()
                brace_count = 0
                func_start = content.find('{', start_pos)
                
                if func_start == -1:
                    continue
                
                for i, char in enumerate(content[func_start:], func_start):
                    if char == '{':
                        brace_count += 1
                    elif char == '}':
                        brace_count -= 1
                        if brace_count == 0:
                            func_body = content[start_pos:i+1]
                            self.logger.debug(f"Fonction de décodage trouvée: {func_name}")
                            return func_body
        
        return None
    
    def _analyze_decode_logic(self, decoder_function: str) -> Dict[str, Any]:
        """Analyse la logique de décodage de la fonction"""
        logic = {
            'uses_xor': False,
            'uses_parseint': False,
            'uses_textdecoder': False,
            'xor_key': None,
            'base': 16,
            'offset': 0
        }
        
        # Vérifier l'utilisation de XOR
        if re.search(r'\^', decoder_function):
            logic['uses_xor'] = True
        
        # Vérifier parseInt
        if 'parseInt' in decoder_function:
            logic['uses_parseint'] = True
            # Extraire la base si spécifiée
            base_match = re.search(r"parseInt\s*\([^,]+,\s*(\d+)\s*\)", decoder_function)
            if base_match:
                logic['base'] = int(base_match.group(1))
        
        # Vérifier TextDecoder
        if 'TextDecoder' in decoder_function:
            logic['uses_textdecoder'] = True
        
        # Extraire les constantes numériques (potentielles clés XOR)
        hex_constants = re.findall(r"0x[0-9a-fA-F]+", decoder_function)
        if hex_constants:
            logic['hex_constants'] = hex_constants
        
        # Extraire les opérations mathématiques
        math_ops = re.findall(r"Math\.\w+\([^)]+\)", decoder_function)
        if math_ops:
            logic['math_operations'] = math_ops
        
        return logic
    
    def _decode_with_logic(self, encoded_array: List[str], logic: Dict[str, Any]) -> List[str]:
        """Décode les chaînes en utilisant la logique extraite"""
        decoded_strings = []
        
        for encoded_string in encoded_array:
            try:
                decoded = self._decode_single_string(encoded_string, logic)
                if decoded:
                    decoded_strings.append(decoded)
                    self.logger.debug(f"Chaîne décodée: {decoded[:50]}...")
            except Exception as e:
                self.logger.warning(f"Erreur lors du décodage de {encoded_string[:20]}...: {e}")
        
        return decoded_strings
    
    def _decode_single_string(self, encoded_string: str, logic: Dict[str, Any]) -> Optional[str]:
        """Décode une chaîne individuelle"""
        if not encoded_string or len(encoded_string) < 10:
            return None
        
        try:
            # Méthode 1: Décodage hexadécimal direct
            if re.match(r"^[0-9a-fA-F]+$", encoded_string):
                try:
                    decoded_bytes = bytes.fromhex(encoded_string)
                    decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
                    
                    if self._is_valid_javascript(decoded_string):
                        return decoded_string
                except:
                    pass
            
            # Méthode 2: Décodage avec XOR
            if logic.get('uses_xor'):
                decoded = self._try_xor_decode_advanced(encoded_string)
                if decoded:
                    return decoded
            
            # Méthode 3: Décodage par paires hexadécimales
            decoded = self._decode_hex_pairs(encoded_string)
            if decoded:
                return decoded
            
            # Méthode 4: Décodage avec offset
            decoded = self._decode_with_offset(encoded_string)
            if decoded:
                return decoded
                
        except Exception as e:
            self.logger.debug(f"Erreur de décodage: {e}")
        
        return None
    
    def _try_xor_decode_advanced(self, hex_string: str) -> Optional[str]:
        """Tentative de décodage XOR avancé"""
        try:
            hex_bytes = bytes.fromhex(hex_string)
        except ValueError:
            return None
        
        # Essayer différentes clés XOR calculées
        potential_keys = []
        
        # Clés basées sur des calculs mathématiques courants
        for i in range(256):
            potential_keys.extend([
                i,
                i ^ 0x20,  # Flip case bit
                (i * 2) & 0xFF,
                (i + 0x20) & 0xFF,
                (i - 0x20) & 0xFF
            ])
        
        # Supprimer les doublons
        potential_keys = list(set(potential_keys))
        
        for key in potential_keys:
            try:
                decoded_bytes = bytes(b ^ key for b in hex_bytes)
                decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
                
                if self._is_valid_javascript(decoded_string):
                    return decoded_string
            except:
                continue
        
        return None
    
    def _decode_hex_pairs(self, hex_string: str) -> Optional[str]:
        """Décode en traitant les paires hexadécimales"""
        if len(hex_string) % 2 != 0:
            return None
        
        try:
            decoded_chars = []
            for i in range(0, len(hex_string), 2):
                hex_pair = hex_string[i:i+2]
                char_code = int(hex_pair, 16)
                decoded_chars.append(chr(char_code))
            
            decoded_string = ''.join(decoded_chars)
            
            if self._is_valid_javascript(decoded_string):
                return decoded_string
        except:
            pass
        
        return None
    
    def _decode_with_offset(self, hex_string: str) -> Optional[str]:
        """Décode avec différents offsets"""
        try:
            hex_bytes = bytes.fromhex(hex_string)
        except ValueError:
            return None
        
        # Essayer différents offsets
        for offset in range(-50, 51):
            try:
                decoded_bytes = bytes((b + offset) & 0xFF for b in hex_bytes)
                decoded_string = decoded_bytes.decode('utf-8', errors='ignore')
                
                if self._is_valid_javascript(decoded_string):
                    return decoded_string
            except:
                continue
        
        return None
    
    def _is_valid_javascript(self, content: str) -> bool:
        """Vérifie si le contenu semble être du JavaScript/HTML valide"""
        if len(content) < 5:
            return False
        
        # Vérifications pour du contenu web valide
        valid_indicators = [
            'http', 'https', 'www', 'function', 'var', 'document', 'window',
            'script', 'html', 'div', 'span', 'class', 'id', 'style', 'href',
            'src', 'onclick', 'onload', 'javascript', 'css', 'body', 'head'
        ]
        
        content_lower = content.lower()
        indicator_count = sum(1 for indicator in valid_indicators if indicator in content_lower)
        
        # Le contenu doit contenir au moins quelques indicateurs valides
        # et ne pas contenir trop de caractères de contrôle
        control_chars = sum(1 for c in content if ord(c) < 32 and c not in '\n\r\t')
        control_ratio = control_chars / len(content) if len(content) > 0 else 1
        
        return indicator_count >= 2 and control_ratio < 0.1
    
    def _reconstruct_javascript(self, decoded_strings: List[str], original_content: str) -> str:
        """Reconstruit le JavaScript final à partir des chaînes décodées"""
        if not decoded_strings:
            return ""
        
        # Combiner toutes les chaînes décodées
        combined = '\n'.join(decoded_strings)
        
        # Nettoyer et formater
        cleaned = self._clean_and_format(combined)
        
        # Si le résultat est trop court, essayer d'extraire plus de contenu
        if len(cleaned) < 200:
            # Essayer d'extraire le contenu des appels document.write
            write_content = self._extract_document_write_content(original_content)
            if write_content:
                cleaned = write_content
        
        return cleaned
    
    def _clean_and_format(self, content: str) -> str:
        """Nettoie et formate le contenu décodé"""
        if not content:
            return ""
        
        # Supprimer les caractères de contrôle problématiques
        cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', content)
        
        # Décoder les séquences d'échappement
        cleaned = cleaned.replace('\\n', '\n')
        cleaned = cleaned.replace('\\t', '\t')
        cleaned = cleaned.replace('\\r', '\r')
        cleaned = cleaned.replace('\\"', '"')
        cleaned = cleaned.replace("\\'", "'")
        
        # Améliorer la lisibilité
        cleaned = re.sub(r';(?!\s*[\n}])', ';\n', cleaned)
        cleaned = re.sub(r'\{(?!\s*[\n}])', '{\n', cleaned)
        cleaned = re.sub(r'\}(?!\s*[\n}])', '}\n', cleaned)
        
        # Nettoyer les espaces multiples
        cleaned = re.sub(r' +', ' ', cleaned)
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
        
        return cleaned.strip()
    
    def _extract_document_write_content(self, content: str) -> str:
        """Extrait le contenu des appels document.write si disponible"""
        # Chercher les patterns document.write avec unescape
        unescape_pattern = r"document\.write\s*\(\s*unescape\s*\(\s*['\"]([^'\"]*)['\"]"
        matches = re.findall(unescape_pattern, content, re.IGNORECASE)
        
        if matches:
            try:
                import urllib.parse
                decoded_parts = []
                for match in matches:
                    decoded = urllib.parse.unquote(match)
                    decoded_parts.append(decoded)
                return '\n'.join(decoded_parts)
            except:
                pass
        
        return ""

