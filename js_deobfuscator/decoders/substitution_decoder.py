"""
Décodeur simplifié pour l'obfuscation par substitution de caractères
"""

import re
from typing import Dict, Any
try:
    from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult
except ImportError:
    from .base import BaseDecoder, DecodingResult

class SubstitutionDecoder(BaseDecoder):
    """Décodeur spécialisé pour les obfuscations par substitution"""
    
    def __init__(self):
        super().__init__("Substitution_Decoder")
        
        # Mappings de substitution les plus courants
        self.substitutions = {
            'gsrtirue': 'continue',
            'gawe': 'case', 
            'vetuvr': 'return',
            'jurgtisr': 'function',
            'zav': 'var',
            'wgvipt': 'script',
            'httpw': 'https',
            'dsgumert': 'document',
            'gsrwsle': 'console',
            'alevt': 'alert',
            'elwe': 'else',
            'ij': 'if',
            'jsv': 'for',
            'fveao': 'break',
            'html': 'html',
            'fsd': 'body',
            'head': 'head',
            'diz': 'div',
            'wpar': 'span',
            'imk': 'img',
            'liro': 'link',
            'meta': 'meta',
            'title': 'title',
            'glaww': 'class',
            'wvg': 'src',
            'hvej': 'href',
            'rame': 'name',
            'zalue': 'value',
            'irput': 'input',
            'futtsr': 'button',
            'jsvm': 'form',
            'lafel': 'label',
            'diwpla': 'display',
            'rsre': 'none',
            'flsgo': 'block',
            'gslsv': 'color',
            'fagokvsurd': 'background',
            'width': 'width',
            'heikht': 'height',
            'mavkir': 'margin',
            'paddirk': 'padding',
            'fsvdev': 'border',
            'jsrt': 'font',
            'tet': 'text',
            'gertev': 'center',
            'middle': 'middle'
        }
    
    def can_decode(self, content: str) -> bool:
        """Vérifie si le contenu peut être décodé par ce décodeur"""
        # Recherche de patterns spécifiques
        patterns = ['gsrtirue', 'gawe', 'vetuvr', 'jurgtisr', 'wgvipt', 'httpw']
        
        matches = 0
        for pattern in patterns:
            if pattern in content:
                matches += 1
        
        return matches >= 3
    
    def get_confidence(self, content: str) -> float:
        """Calcule le niveau de confiance pour ce décodeur"""
        if not self.can_decode(content):
            return 0.0
        
        # Compter les mots obfusqués reconnus
        recognized = 0
        for obfuscated in self.substitutions.keys():
            if obfuscated in content:
                recognized += 1
        
        return min(recognized / 10, 1.0)
    
    def get_priority(self) -> int:
        """Priorité très élevée pour ce type d'obfuscation"""
        return 95
    
    def decode(self, content: str) -> DecodingResult:
        """Décode le contenu JavaScript obfusqué par substitution"""
        result = DecodingResult()
        
        try:
            if not self.can_decode(content):
                result.error = "Le contenu ne semble pas utiliser d'obfuscation par substitution"
                return result
            
            result.add_step("Analyse", "Analyse du contenu d'entrée")
            
            # Appliquer les substitutions
            decoded = content
            substitutions_applied = 0
            
            for obfuscated, original in self.substitutions.items():
                if obfuscated in decoded:
                    # Utiliser des limites de mots pour éviter les substitutions partielles
                    pattern = r'\b' + re.escape(obfuscated) + r'\b'
                    old_decoded = decoded
                    decoded = re.sub(pattern, original, decoded, flags=re.IGNORECASE)
                    if decoded != old_decoded:
                        substitutions_applied += 1
            
            result.add_step("Substitution", f"Application de {substitutions_applied} substitutions")
            
            # Nettoyer et formater
            cleaned = self._clean_content(decoded)
            result.add_step("Nettoyage", "Nettoyage et formatage du contenu")
            
            if len(cleaned) > 50 and substitutions_applied > 0:
                result.success = True
                result.decoded_content = cleaned
                result.metadata = {
                    'decoder_type': 'Substitution',
                    'confidence': self.get_confidence(content),
                    'original_length': len(content),
                    'decoded_length': len(cleaned),
                    'substitutions_applied': substitutions_applied
                }
            else:
                result.error = "Le décodage n'a pas produit de contenu valide"
        
        except Exception as e:
            result.error = f"Erreur lors du décodage par substitution: {str(e)}"
            self.logger.error(result.error)
        
        return result
    
    def _clean_content(self, content: str) -> str:
        """Nettoie et formate le contenu décodé"""
        if not content:
            return ""
        
        # Supprimer les caractères de contrôle
        cleaned = re.sub(r'[\x00-\x08\x0B\x0C\x0E-\x1F\x7F]', '', content)
        
        # Corriger les espaces multiples
        cleaned = re.sub(r' +', ' ', cleaned)
        
        # Corriger les retours à la ligne multiples
        cleaned = re.sub(r'\n\s*\n\s*\n', '\n\n', cleaned)
        
        # Améliorer la lisibilité
        cleaned = re.sub(r';(?!\s*[\n}])', ';\n', cleaned)
        cleaned = re.sub(r'\{(?!\s*[\n}])', '{\n', cleaned)
        cleaned = re.sub(r'(?<![\n\s])\}', '\n}', cleaned)
        
        return cleaned.strip()

