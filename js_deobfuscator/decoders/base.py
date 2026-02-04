"""
Classe de base pour tous les décodeurs JavaScript
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
import logging

class DecodingResult:
    """Résultat d'une opération de décodage"""
    
    def __init__(self, success: bool = False, decoded_content: str = "", 
                 error: Optional[str] = None, metadata: Optional[Dict[str, Any]] = None):
        self.success = success
        self.decoded_content = decoded_content
        self.error = error
        self.metadata = metadata or {}
        self.steps = []
    
    def add_step(self, step_name: str, description: str, success: bool = True):
        """Ajoute une étape au processus de décodage"""
        self.steps.append({
            'name': step_name,
            'description': description,
            'success': success
        })
    
    def generate_report(self) -> str:
        """Génère un rapport détaillé du décodage"""
        report = []
        report.append("=== RAPPORT DE DÉCODAGE ===\n")
        report.append(f"Statut: {'SUCCÈS' if self.success else 'ÉCHEC'}")
        
        if self.error:
            report.append(f"Erreur: {self.error}")
        
        report.append(f"\nÉtapes du décodage ({len(self.steps)}):")
        for i, step in enumerate(self.steps, 1):
            status = "✓" if step['success'] else "✗"
            report.append(f"{i}. {status} {step['name']}: {step['description']}")
        
        if self.metadata:
            report.append(f"\nMétadonnées:")
            for key, value in self.metadata.items():
                report.append(f"  {key}: {value}")
        
        if self.success and self.decoded_content:
            report.append(f"\nTaille du contenu décodé: {len(self.decoded_content)} caractères")
        
        return "\n".join(report)

class BaseDecoder(ABC):
    """Classe de base abstraite pour tous les décodeurs"""
    
    def __init__(self, name: str):
        self.name = name
        self.logger = logging.getLogger(f"{__name__}.{name}")
    
    @abstractmethod
    def can_decode(self, content: str) -> bool:
        """
        Vérifie si ce décodeur peut traiter le contenu donné
        
        Args:
            content: Contenu à analyser
            
        Returns:
            True si le décodeur peut traiter ce contenu
        """
        pass
    
    @abstractmethod
    def decode(self, content: str) -> DecodingResult:
        """
        Effectue le décodage du contenu
        
        Args:
            content: Contenu à décoder
            
        Returns:
            Résultat du décodage
        """
        pass
    
    @abstractmethod
    def get_confidence(self, content: str) -> float:
        """
        Retourne le niveau de confiance pour ce décodeur sur le contenu donné
        
        Args:
            content: Contenu à analyser
            
        Returns:
            Niveau de confiance entre 0.0 et 1.0
        """
        pass
    
    def get_priority(self) -> int:
        """
        Retourne la priorité de ce décodeur (plus élevé = plus prioritaire)
        
        Returns:
            Priorité du décodeur
        """
        return 50  # Priorité par défaut
    
    def preprocess(self, content: str) -> str:
        """
        Préprocessing optionnel du contenu avant décodage
        
        Args:
            content: Contenu à préprocesser
            
        Returns:
            Contenu préprocessé
        """
        return content
    
    def postprocess(self, content: str) -> str:
        """
        Post-processing optionnel du contenu après décodage
        
        Args:
            content: Contenu à post-processer
            
        Returns:
            Contenu post-processé
        """
        return content
    
    def validate_result(self, original: str, decoded: str) -> bool:
        """
        Valide le résultat du décodage
        
        Args:
            original: Contenu original
            decoded: Contenu décodé
            
        Returns:
            True si le résultat semble valide
        """
        # Validation basique : le contenu décodé ne doit pas être vide
        # et doit être différent de l'original
        return len(decoded) > 0 and decoded != original
    
    def extract_metadata(self, content: str) -> Dict[str, Any]:
        """
        Extrait des métadonnées du contenu
        
        Args:
            content: Contenu à analyser
            
        Returns:
            Dictionnaire de métadonnées
        """
        return {
            'decoder_name': self.name,
            'content_length': len(content),
            'content_preview': content[:100] + '...' if len(content) > 100 else content
        }

class ChainableDecoder(BaseDecoder):
    """Décodeur qui peut être chaîné avec d'autres décodeurs"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.next_decoder = None
    
    def set_next(self, decoder: 'BaseDecoder') -> 'BaseDecoder':
        """
        Définit le prochain décodeur dans la chaîne
        
        Args:
            decoder: Décodeur suivant
            
        Returns:
            Le décodeur suivant
        """
        self.next_decoder = decoder
        return decoder
    
    def decode_chain(self, content: str) -> DecodingResult:
        """
        Décode le contenu en utilisant la chaîne de décodeurs
        
        Args:
            content: Contenu à décoder
            
        Returns:
            Résultat du décodage
        """
        result = self.decode(content)
        
        if result.success and self.next_decoder:
            # Continuer avec le décodeur suivant
            next_result = self.next_decoder.decode_chain(result.decoded_content)
            if next_result.success:
                # Fusionner les résultats
                result.decoded_content = next_result.decoded_content
                result.steps.extend(next_result.steps)
                result.metadata.update(next_result.metadata)
        
        return result

class MultiStageDecoder(BaseDecoder):
    """Décodeur multi-étapes pour les obfuscations complexes"""
    
    def __init__(self, name: str):
        super().__init__(name)
        self.stages = []
    
    def add_stage(self, stage_func, stage_name: str):
        """
        Ajoute une étape de décodage
        
        Args:
            stage_func: Fonction de décodage pour cette étape
            stage_name: Nom de l'étape
        """
        self.stages.append((stage_func, stage_name))
    
    def decode(self, content: str) -> DecodingResult:
        """
        Décode le contenu en appliquant toutes les étapes
        
        Args:
            content: Contenu à décoder
            
        Returns:
            Résultat du décodage
        """
        result = DecodingResult()
        current_content = content
        
        try:
            for stage_func, stage_name in self.stages:
                self.logger.debug(f"Application de l'étape: {stage_name}")
                
                stage_result = stage_func(current_content)
                
                if isinstance(stage_result, str):
                    current_content = stage_result
                    result.add_step(stage_name, f"Étape {stage_name} appliquée avec succès")
                else:
                    result.add_step(stage_name, f"Échec de l'étape {stage_name}", False)
                    result.error = f"Erreur dans l'étape {stage_name}"
                    return result
            
            result.success = True
            result.decoded_content = current_content
            result.metadata = self.extract_metadata(content)
            
        except Exception as e:
            result.error = f"Erreur lors du décodage multi-étapes: {str(e)}"
            self.logger.error(result.error)
        
        return result

