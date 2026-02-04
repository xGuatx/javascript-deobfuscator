"""
Module d'analyse et d'extraction de JavaScript depuis HTML
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from bs4 import BeautifulSoup

class HTMLJSParser:
    """Analyseur HTML pour extraire et analyser le JavaScript obfusqué"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def extract_javascript(self, html_content: str) -> str:
        """
        Extrait tout le JavaScript d'un fichier HTML ou traite directement le JavaScript
        
        Args:
            html_content: Contenu HTML ou JavaScript à analyser
            
        Returns:
            JavaScript extrait et concaténé
        """
        # Vérifier si le contenu semble être du JavaScript direct (obfusqué)
        if self._is_direct_javascript(html_content):
            self.logger.debug(f"Contenu JavaScript direct détecté: {len(html_content)} caractères")
            return html_content
        
        # Sinon, traiter comme du HTML
        try:
            soup = BeautifulSoup(html_content, 'html.parser')
            js_blocks = []
            
            # Extraction des balises script
            script_tags = soup.find_all('script')
            
            for script in script_tags:
                if script.string:
                    js_blocks.append(script.string)
                elif script.get('src'):
                    self.logger.warning(f"Script externe ignoré: {script.get('src')}")
            
            # Extraction des événements JavaScript inline
            inline_js = self._extract_inline_javascript(soup)
            if inline_js:
                js_blocks.extend(inline_js)
            
            combined_js = '\n'.join(js_blocks)
            self.logger.debug(f"JavaScript extrait: {len(combined_js)} caractères")
            
            return combined_js
            
        except Exception as e:
            self.logger.error(f"Erreur lors de l'extraction JavaScript: {e}")
            # En cas d'erreur, retourner le contenu original s'il semble être du JS
            if self._is_direct_javascript(html_content):
                return html_content
            return ""
    
    def _is_direct_javascript(self, content: str) -> bool:
        """
        Vérifie si le contenu semble être du JavaScript direct (possiblement obfusqué)
        
        Args:
            content: Contenu à analyser
            
        Returns:
            True si c'est probablement du JavaScript direct
        """
        # Indicateurs de JavaScript obfusqué
        js_indicators = [
            r"var\s+\w+\s*=\s*\[",  # Déclarations de tableaux
            r"function\s+\w+\s*\(",  # Déclarations de fonctions
            r"document\.write",  # Appels document.write
            r"gsrtirue",  # Patterns d'obfuscation spécifiques
            r"jurgtisr",  # Patterns d'obfuscation spécifiques
            r"vetuvr",   # Patterns d'obfuscation spécifiques
            r"['\"][0-9a-fA-F]{20,}['\"]",  # Chaînes hexadécimales longues
            r"String\.fromCharCode",  # Conversion de caractères
            r"unescape\s*\(",  # Fonction unescape
        ]
        
        # Vérifier la présence de balises HTML
        html_tags = re.findall(r'<[^>]+>', content)
        
        # Si peu ou pas de balises HTML et présence d'indicateurs JS
        if len(html_tags) < 5:  # Très peu de balises HTML
            js_matches = sum(1 for pattern in js_indicators if re.search(pattern, content))
            return js_matches >= 2
        
        return False
    
    def _extract_inline_javascript(self, soup: BeautifulSoup) -> List[str]:
        """Extrait le JavaScript inline des attributs HTML"""
        inline_js = []
        
        # Attributs contenant potentiellement du JavaScript
        js_attributes = ['onclick', 'onload', 'onmouseover', 'onmouseout', 'onfocus', 'onblur']
        
        for attr in js_attributes:
            elements = soup.find_all(attrs={attr: True})
            for element in elements:
                js_code = element.get(attr)
                if js_code:
                    inline_js.append(js_code)
        
        return inline_js
    
    def analyze_obfuscation_patterns(self, js_content: str) -> Dict[str, any]:
        """
        Analyse le JavaScript pour identifier les patterns d'obfuscation
        
        Args:
            js_content: Code JavaScript à analyser
            
        Returns:
            Dictionnaire contenant les patterns détectés
        """
        patterns = {
            'hex_strings': self._detect_hex_strings(js_content),
            'encoded_arrays': self._detect_encoded_arrays(js_content),
            'obfuscated_functions': self._detect_obfuscated_functions(js_content),
            'string_concatenation': self._detect_string_concatenation(js_content),
            'eval_usage': self._detect_eval_usage(js_content),
            'unicode_escape': self._detect_unicode_escape(js_content),
            'base64_content': self._detect_base64_content(js_content)
        }
        
        return patterns
    
    def _detect_hex_strings(self, content: str) -> Dict[str, any]:
        """Détecte les chaînes hexadécimales"""
        hex_pattern = r"'[0-9a-fA-F]{10,}'"
        matches = re.findall(hex_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'samples': matches[:5],  # Premiers 5 exemples
            'confidence': min(len(matches) / 10, 1.0)  # Confiance basée sur le nombre
        }
    
    def _detect_encoded_arrays(self, content: str) -> Dict[str, any]:
        """Détecte les tableaux de chaînes encodées"""
        # Pattern pour détecter des tableaux avec des chaînes longues
        array_pattern = r"var\s+\w+\s*=\s*\[(['\"][0-9a-fA-F]{20,}['\"](?:\s*,\s*['\"][0-9a-fA-F]{20,}['\"])*)\]"
        matches = re.findall(array_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'confidence': min(len(matches) / 3, 1.0)
        }
    
    def _detect_obfuscated_functions(self, content: str) -> Dict[str, any]:
        """Détecte les fonctions avec des noms obfusqués"""
        # Fonctions avec des noms aléatoires longs
        func_pattern = r"function\s+[a-zA-Z_$][a-zA-Z0-9_$]{15,}\s*\("
        matches = re.findall(func_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'confidence': min(len(matches) / 5, 1.0)
        }
    
    def _detect_string_concatenation(self, content: str) -> Dict[str, any]:
        """Détecte la concaténation excessive de chaînes"""
        # Pattern pour détecter de nombreuses concaténations
        concat_pattern = r"['\"][^'\"]*['\"](\s*\+\s*['\"][^'\"]*['\"]){5,}"
        matches = re.findall(concat_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'confidence': min(len(matches) / 10, 1.0)
        }
    
    def _detect_eval_usage(self, content: str) -> Dict[str, any]:
        """Détecte l'utilisation d'eval et de fonctions similaires"""
        eval_patterns = [
            r"\beval\s*\(",
            r"\bFunction\s*\(",
            r"window\[.*\]\s*\(",
            r"this\[.*\]\s*\("
        ]
        
        total_matches = 0
        for pattern in eval_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            total_matches += len(matches)
        
        return {
            'found': total_matches > 0,
            'count': total_matches,
            'confidence': min(total_matches / 5, 1.0)
        }
    
    def _detect_unicode_escape(self, content: str) -> Dict[str, any]:
        """Détecte les séquences d'échappement Unicode"""
        unicode_pattern = r"\\u[0-9a-fA-F]{4}"
        matches = re.findall(unicode_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'confidence': min(len(matches) / 20, 1.0)
        }
    
    def _detect_base64_content(self, content: str) -> Dict[str, any]:
        """Détecte le contenu encodé en Base64"""
        # Pattern pour détecter des chaînes Base64 longues
        base64_pattern = r"['\"][A-Za-z0-9+/]{50,}={0,2}['\"]"
        matches = re.findall(base64_pattern, content)
        
        return {
            'found': len(matches) > 0,
            'count': len(matches),
            'confidence': min(len(matches) / 5, 1.0)
        }
    
    def extract_obfuscated_data(self, js_content: str) -> Dict[str, any]:
        """
        Extrait les données obfusquées spécifiques du JavaScript
        
        Args:
            js_content: Code JavaScript à analyser
            
        Returns:
            Dictionnaire contenant les données extraites
        """
        data = {
            'arrays': self._extract_arrays(js_content),
            'functions': self._extract_functions(js_content),
            'variables': self._extract_variables(js_content),
            'strings': self._extract_strings(js_content)
        }
        
        return data
    
    def _extract_arrays(self, content: str) -> List[Dict[str, any]]:
        """Extrait les tableaux de données"""
        arrays = []
        
        # Pattern pour extraire les tableaux avec leurs noms
        array_pattern = r"var\s+(\w+)\s*=\s*\[([^\]]+)\]"
        matches = re.finditer(array_pattern, content, re.DOTALL)
        
        for match in matches:
            var_name = match.group(1)
            array_content = match.group(2)
            
            # Extraction des éléments du tableau
            elements = re.findall(r"['\"]([^'\"]*)['\"]", array_content)
            
            arrays.append({
                'name': var_name,
                'elements': elements,
                'element_count': len(elements),
                'raw_content': array_content[:200] + '...' if len(array_content) > 200 else array_content
            })
        
        return arrays
    
    def _extract_functions(self, content: str) -> List[Dict[str, any]]:
        """Extrait les fonctions et leurs signatures"""
        functions = []
        
        # Pattern pour extraire les fonctions
        func_pattern = r"function\s+(\w+)\s*\(([^)]*)\)\s*\{"
        matches = re.finditer(func_pattern, content)
        
        for match in matches:
            func_name = match.group(1)
            parameters = match.group(2)
            
            functions.append({
                'name': func_name,
                'parameters': [p.strip() for p in parameters.split(',') if p.strip()],
                'is_obfuscated': len(func_name) > 15 or not func_name.isalnum()
            })
        
        return functions
    
    def _extract_variables(self, content: str) -> List[Dict[str, any]]:
        """Extrait les déclarations de variables"""
        variables = []
        
        # Pattern pour extraire les variables
        var_pattern = r"var\s+(\w+)\s*=\s*([^;]+);"
        matches = re.finditer(var_pattern, content)
        
        for match in matches:
            var_name = match.group(1)
            var_value = match.group(2).strip()
            
            variables.append({
                'name': var_name,
                'value_preview': var_value[:100] + '...' if len(var_value) > 100 else var_value,
                'is_obfuscated': len(var_name) > 15 or not var_name.isalnum()
            })
        
        return variables
    
    def _extract_strings(self, content: str) -> List[str]:
        """Extrait toutes les chaînes de caractères"""
        # Pattern pour extraire les chaînes
        string_pattern = r"['\"]([^'\"]*)['\"]"
        matches = re.findall(string_pattern, content)
        
        # Filtrer les chaînes longues qui pourraient être encodées
        long_strings = [s for s in matches if len(s) > 20]
        
        return long_strings[:50]  # Limiter à 50 exemples

