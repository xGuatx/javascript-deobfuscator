"""
Module de formatage de la sortie décodée
"""

import re
import json
from typing import Dict, Any

class OutputFormatter:
    """Formateur pour la sortie du code JavaScript décodé"""
    
    def __init__(self):
        pass
    
    def format(self, content: str, format_type: str = 'pretty') -> str:
        """
        Formate le contenu selon le type spécifié
        
        Args:
            content: Contenu à formater
            format_type: Type de formatage ('raw', 'pretty', 'minified')
            
        Returns:
            Contenu formaté
        """
        if format_type == 'raw':
            return content
        elif format_type == 'pretty':
            return self._pretty_format(content)
        elif format_type == 'minified':
            return self._minify(content)
        else:
            raise ValueError(f"Format non supporté: {format_type}")
    
    def _pretty_format(self, content: str) -> str:
        """Formate le code pour une meilleure lisibilité"""
        
        # Nettoyer le contenu
        formatted = content.strip()
        
        # Ajouter des retours à la ligne après les points-virgules
        formatted = re.sub(r';(?!\s*$)', ';\\n', formatted)
        
        # Ajouter des retours à la ligne après les accolades ouvrantes
        formatted = re.sub(r'\{(?!\s*$)', '{\\n', formatted)
        
        # Ajouter des retours à la ligne avant les accolades fermantes
        formatted = re.sub(r'(?<!^)\}', '\\n}', formatted)
        
        # Indenter le code
        formatted = self._indent_code(formatted)
        
        # Nettoyer les lignes vides multiples
        formatted = re.sub(r'\\n\\s*\\n\\s*\\n', '\\n\\n', formatted)
        
        return formatted
    
    def _indent_code(self, content: str) -> str:
        """Ajoute une indentation au code JavaScript"""
        lines = content.split('\\n')
        indented_lines = []
        indent_level = 0
        
        for line in lines:
            line = line.strip()
            if not line:
                indented_lines.append('')
                continue
            
            # Diminuer l'indentation pour les accolades fermantes
            if line.startswith('}'):
                indent_level = max(0, indent_level - 1)
            
            # Ajouter l'indentation
            indented_line = '  ' * indent_level + line
            indented_lines.append(indented_line)
            
            # Augmenter l'indentation pour les accolades ouvrantes
            if line.endswith('{'):
                indent_level += 1
        
        return '\\n'.join(indented_lines)
    
    def _minify(self, content: str) -> str:
        """Minifie le code JavaScript"""
        
        # Supprimer les commentaires
        minified = re.sub(r'//.*$', '', content, flags=re.MULTILINE)
        minified = re.sub(r'/\\*.*?\\*/', '', minified, flags=re.DOTALL)
        
        # Supprimer les espaces multiples
        minified = re.sub(r'\\s+', ' ', minified)
        
        # Supprimer les espaces autour des opérateurs
        minified = re.sub(r'\\s*([{}();,=+\\-*/])\\s*', r'\\1', minified)
        
        # Supprimer les retours à la ligne inutiles
        minified = minified.replace('\\n', '').replace('\\r', '')
        
        return minified.strip()
    
    def format_report(self, result_data: Dict[str, Any]) -> str:
        """
        Formate un rapport de décodage
        
        Args:
            result_data: Données du résultat de décodage
            
        Returns:
            Rapport formaté
        """
        report_lines = []
        
        # En-tête
        report_lines.append("=" * 60)
        report_lines.append("RAPPORT DE DÉCODAGE JAVASCRIPT")
        report_lines.append("=" * 60)
        report_lines.append("")
        
        # Informations générales
        if 'metadata' in result_data:
            metadata = result_data['metadata']
            
            report_lines.append("INFORMATIONS GÉNÉRALES:")
            report_lines.append("-" * 25)
            
            if 'decoder_used' in metadata:
                report_lines.append(f"Décodeur utilisé: {metadata['decoder_used']}")
            
            if 'confidence' in metadata:
                report_lines.append(f"Niveau de confiance: {metadata['confidence']:.2%}")
            
            if 'decoding_time' in metadata:
                report_lines.append(f"Temps de décodage: {metadata['decoding_time']:.2f}s")
            
            if 'content_length' in metadata:
                report_lines.append(f"Taille du contenu: {metadata['content_length']} caractères")
            
            report_lines.append("")
        
        # Étapes de décodage
        if 'steps' in result_data:
            steps = result_data['steps']
            
            report_lines.append("ÉTAPES DE DÉCODAGE:")
            report_lines.append("-" * 20)
            
            for i, step in enumerate(steps, 1):
                status = "✓" if step.get('success', True) else "✗"
                report_lines.append(f"{i}. {status} {step['name']}")
                if 'description' in step:
                    report_lines.append(f"   {step['description']}")
            
            report_lines.append("")
        
        # Résultat
        report_lines.append("RÉSULTAT:")
        report_lines.append("-" * 10)
        
        if result_data.get('success', False):
            report_lines.append("✓ Décodage réussi")
            
            if 'decoded_content' in result_data:
                content_length = len(result_data['decoded_content'])
                report_lines.append(f"Taille du contenu décodé: {content_length} caractères")
                
                # Aperçu du contenu décodé
                preview = result_data['decoded_content'][:200]
                if len(result_data['decoded_content']) > 200:
                    preview += "..."
                
                report_lines.append("")
                report_lines.append("Aperçu du contenu décodé:")
                report_lines.append("-" * 30)
                report_lines.append(preview)
        else:
            report_lines.append("✗ Échec du décodage")
            
            if 'error' in result_data:
                report_lines.append(f"Erreur: {result_data['error']}")
        
        report_lines.append("")
        report_lines.append("=" * 60)
        
        return "\\n".join(report_lines)
    
    def format_analysis(self, analysis_data: Dict[str, Any]) -> str:
        """
        Formate une analyse de contenu
        
        Args:
            analysis_data: Données d'analyse
            
        Returns:
            Analyse formatée
        """
        lines = []
        
        lines.append("ANALYSE DU CONTENU:")
        lines.append("=" * 20)
        lines.append("")
        
        if 'content_length' in analysis_data:
            lines.append(f"Taille du contenu: {analysis_data['content_length']} caractères")
        
        if 'decoder_recommendations' in analysis_data:
            recommendations = analysis_data['decoder_recommendations']
            
            lines.append("")
            lines.append("DÉCODEURS RECOMMANDÉS:")
            lines.append("-" * 25)
            
            if recommendations:
                for i, rec in enumerate(recommendations, 1):
                    confidence_pct = rec['confidence'] * 100
                    lines.append(f"{i}. {rec['name']} (confiance: {confidence_pct:.1f}%)")
            else:
                lines.append("Aucun décodeur recommandé")
        
        if 'confidence_scores' in analysis_data:
            scores = analysis_data['confidence_scores']
            
            lines.append("")
            lines.append("SCORES DE CONFIANCE:")
            lines.append("-" * 20)
            
            for decoder_name, score in scores.items():
                score_pct = score * 100
                lines.append(f"{decoder_name}: {score_pct:.1f}%")
        
        return "\\n".join(lines)
    
    def export_json(self, data: Dict[str, Any], pretty: bool = True) -> str:
        """
        Exporte les données au format JSON
        
        Args:
            data: Données à exporter
            pretty: Si True, formate le JSON pour la lisibilité
            
        Returns:
            JSON formaté
        """
        if pretty:
            return json.dumps(data, indent=2, ensure_ascii=False)
        else:
            return json.dumps(data, ensure_ascii=False)

