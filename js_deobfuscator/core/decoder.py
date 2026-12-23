"""
Moteur de décodage principal qui coordonne tous les décodeurs
"""

import logging
import threading
import time
from typing import List, Dict, Any, Optional, Type
import importlib
import pkgutil

try:
    from js_deobfuscator.decoders.base import BaseDecoder, DecodingResult
    from js_deobfuscator.decoders.xor_decoder import XORDecoder
    from js_deobfuscator.decoders.simple_decoder import SimpleDecoder
    from js_deobfuscator.decoders.advanced_decoder import AdvancedDecoder
    from js_deobfuscator.decoders.substitution_decoder import SubstitutionDecoder
except ImportError:
    # Fallback pour les imports locaux
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).parent.parent))
    from decoders.base import BaseDecoder, DecodingResult
    from decoders.xor_decoder import XORDecoder
    from decoders.simple_decoder import SimpleDecoder
    from decoders.advanced_decoder import AdvancedDecoder
    from decoders.substitution_decoder import SubstitutionDecoder

class DecoderEngine:
    """Moteur principal de décodage JavaScript"""
    
    def __init__(self, timeout: int = 30):
        self.logger = logging.getLogger(__name__)
        self.timeout = timeout
        self.decoders: List[BaseDecoder] = []
        self.forced = False  # True si l'utilisateur a choisi les décodeurs
        self.load_decoders()
    
    def load_decoders(self):
        """Charge automatiquement tous les décodeurs disponibles"""
        self.logger.debug("Chargement des décodeurs...")
        
        # Décodeurs intégrés
        built_in_decoders = [
            SubstitutionDecoder(),
            AdvancedDecoder(),
            SimpleDecoder(),
            XORDecoder(),
        ]
        
        for decoder in built_in_decoders:
            self.add_decoder(decoder)
        
        # Chargement dynamique des décodeurs personnalisés
        self._load_custom_decoders()
        
        # Trier les décodeurs par priorité
        self.decoders.sort(key=lambda d: d.get_priority(), reverse=True)
        
        self.logger.info(f"{len(self.decoders)} décodeurs chargés")
    
    def _load_custom_decoders(self):
        """Charge dynamiquement les décodeurs personnalisés"""
        try:
            import js_deobfuscator.decoders as decoders_package
            
            for importer, modname, ispkg in pkgutil.iter_modules(decoders_package.__path__):
                if modname not in ['base', 'xor_decoder', '__init__']:
                    try:
                        module = importlib.import_module(f'js_deobfuscator.decoders.{modname}')
                        
                        # Rechercher les classes qui héritent de BaseDecoder
                        for attr_name in dir(module):
                            attr = getattr(module, attr_name)
                            if (isinstance(attr, type) and 
                                issubclass(attr, BaseDecoder) and 
                                attr != BaseDecoder):
                                
                                decoder_instance = attr()
                                self.add_decoder(decoder_instance)
                                self.logger.debug(f"Décodeur personnalisé chargé: {decoder_instance.name}")
                    
                    except Exception as e:
                        self.logger.warning(f"Erreur lors du chargement du décodeur {modname}: {e}")
        
        except ImportError:
            self.logger.debug("Aucun décodeur personnalisé trouvé")
    
    def add_decoder(self, decoder: BaseDecoder):
        """
        Ajoute un décodeur au moteur
        
        Args:
            decoder: Instance du décodeur à ajouter
        """
        if decoder.name not in [d.name for d in self.decoders]:
            self.decoders.append(decoder)
            self.logger.debug(f"Décodeur ajouté: {decoder.name}")
    
    def remove_decoder(self, decoder_name: str):
        """
        Supprime un décodeur du moteur
        
        Args:
            decoder_name: Nom du décodeur à supprimer
        """
        self.decoders = [d for d in self.decoders if d.name != decoder_name]
        self.logger.debug(f"Décodeur supprimé: {decoder_name}")
    
    def set_decoders(self, decoder_names: List[str]):
        """
        Configure le moteur pour utiliser uniquement les décodeurs spécifiés
        
        Args:
            decoder_names: Liste des noms de décodeurs à utiliser
        """
        # Accepter le nom complet (XOR_Decoder) ou court (xor)
        available_decoders = {d.name.lower().replace('_decoder', ''): d for d in self.decoders}
        selected_decoders = []
        
        for name in decoder_names:
            key = name.lower().replace('_decoder', '')
            if key in available_decoders:
                selected_decoders.append(available_decoders[key])
            else:
                self.logger.warning(f"Décodeur non trouvé: {name}")
        
        if selected_decoders:
            self.decoders = selected_decoders
            self.forced = True
            self.logger.info(f"Décodeurs sélectionnés: {[d.name for d in self.decoders]}")
        else:
            self.logger.warning("Aucun décodeur valide sélectionné, utilisation de tous les décodeurs")
    
    def get_available_decoders(self) -> List[str]:
        """
        Retourne la liste des décodeurs disponibles
        
        Returns:
            Liste des noms de décodeurs
        """
        return [decoder.name for decoder in self.decoders]
    
    def analyze_content(self, content: str) -> Dict[str, Any]:
        """
        Analyse le contenu pour déterminer les meilleurs décodeurs
        
        Args:
            content: Contenu à analyser
            
        Returns:
            Analyse du contenu avec recommandations de décodeurs
        """
        analysis = {
            'content_length': len(content),
            'decoder_recommendations': [],
            'confidence_scores': {}
        }
        
        for decoder in self.decoders:
            try:
                can_decode = decoder.can_decode(content)
                confidence = decoder.get_confidence(content) if can_decode else 0.0
                
                analysis['confidence_scores'][decoder.name] = confidence
                
                # Seuil de confiance minimum, sauf si le décodeur a été choisi explicitement
                if can_decode and (confidence >= 0.3 or self.forced):
                    analysis['decoder_recommendations'].append({
                        'name': decoder.name,
                        'confidence': confidence,
                        'priority': decoder.get_priority()
                    })
            
            except Exception as e:
                self.logger.warning(f"Erreur lors de l'analyse avec {decoder.name}: {e}")
        
        # Trier les recommandations par confiance et priorité
        analysis['decoder_recommendations'].sort(
            key=lambda x: (x['confidence'], x['priority']), 
            reverse=True
        )
        
        return analysis
    
    def decode_content(self, content: str) -> DecodingResult:
        """
        Décode le contenu en utilisant le meilleur décodeur disponible
        
        Args:
            content: Contenu à décoder
            
        Returns:
            Résultat du décodage
        """
        self.logger.info("Début du décodage...")
        start_time = time.time()
        
        # Analyser le contenu pour choisir les meilleurs décodeurs
        analysis = self.analyze_content(content)
        
        if not analysis['decoder_recommendations']:
            result = DecodingResult()
            result.error = "Aucun décodeur approprié trouvé pour ce contenu"
            return result
        
        # Essayer les décodeurs dans l'ordre de confiance
        for recommendation in analysis['decoder_recommendations']:
            decoder_name = recommendation['name']
            confidence = recommendation['confidence']
            
            decoder = next((d for d in self.decoders if d.name == decoder_name), None)
            if not decoder:
                continue
            
            self.logger.info(f"Tentative avec {decoder_name} (confiance: {confidence:.2f})")
            
            try:
                # Décodage avec timeout
                result = self._decode_with_timeout(decoder, content)
                
                if result.success:
                    elapsed_time = time.time() - start_time
                    result.metadata['decoding_time'] = elapsed_time
                    result.metadata['decoder_used'] = decoder_name
                    result.metadata['confidence'] = confidence
                    
                    self.logger.info(f"Décodage réussi avec {decoder_name} en {elapsed_time:.2f}s")
                    return result
                else:
                    self.logger.debug(f"Échec avec {decoder_name}: {result.error}")
            
            except Exception as e:
                self.logger.warning(f"Erreur avec {decoder_name}: {e}")
        
        # Aucun décodeur n'a réussi
        result = DecodingResult()
        result.error = "Tous les décodeurs ont échoué"
        result.metadata['attempted_decoders'] = [r['name'] for r in analysis['decoder_recommendations']]
        
        return result
    
    def _decode_with_timeout(self, decoder: BaseDecoder, content: str) -> DecodingResult:
        """
        Décode le contenu avec un timeout
        
        Args:
            decoder: Décodeur à utiliser
            content: Contenu à décoder
            
        Returns:
            Résultat du décodage
        """
        # Thread démon : un décodeur bloqué ne doit pas retenir le programme
        results = []
        worker = threading.Thread(
            target=lambda: results.append(decoder.decode(content)), daemon=True
        )
        worker.start()
        worker.join(self.timeout)
        
        if results:
            return results[0]
        
        result = DecodingResult()
        if worker.is_alive():
            result.error = f"Timeout ({self.timeout}s) atteint pour {decoder.name}"
        else:
            result.error = f"Erreur interne de {decoder.name}"
        return result
    
    def decode_with_multiple_decoders(self, content: str) -> List[DecodingResult]:
        """
        Tente le décodage avec tous les décodeurs compatibles
        
        Args:
            content: Contenu à décoder
            
        Returns:
            Liste des résultats de décodage
        """
        results = []
        analysis = self.analyze_content(content)
        
        for recommendation in analysis['decoder_recommendations']:
            decoder_name = recommendation['name']
            decoder = next((d for d in self.decoders if d.name == decoder_name), None)
            
            if decoder:
                try:
                    result = self._decode_with_timeout(decoder, content)
                    result.metadata['decoder_name'] = decoder_name
                    result.metadata['confidence'] = recommendation['confidence']
                    results.append(result)
                
                except Exception as e:
                    error_result = DecodingResult()
                    error_result.error = f"Erreur avec {decoder_name}: {e}"
                    error_result.metadata['decoder_name'] = decoder_name
                    results.append(error_result)
        
        return results
    
    def get_decoder_info(self) -> Dict[str, Any]:
        """
        Retourne des informations sur tous les décodeurs chargés
        
        Returns:
            Informations sur les décodeurs
        """
        info = {
            'total_decoders': len(self.decoders),
            'decoders': []
        }
        
        for decoder in self.decoders:
            decoder_info = {
                'name': decoder.name,
                'priority': decoder.get_priority(),
                'class': decoder.__class__.__name__,
                'module': decoder.__class__.__module__
            }
            info['decoders'].append(decoder_info)
        
        return info

