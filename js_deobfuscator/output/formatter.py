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
    
    # Chaînes et commentaires, à ne jamais modifier lors du formatage
    _TOKENS = re.compile(
        r'"(?:\\.|[^"\\\n])*"'
        r"|'(?:\\.|[^'\\\n])*'"
        r'|`(?:\\.|[^`\\])*`'
        r'|/\*.*?\*/'
        r'|(?<!:)//[^\n]*'
        r'|.',
        re.DOTALL
    )
    
    def _pretty_format(self, content: str) -> str:
        """Formate le code pour une meilleure lisibilité"""
        
        parts = []
        brackets = []
        
        for token in self._TOKENS.findall(content.strip()):
            if token in ('(', '{'):
                brackets.append(token)
            elif token in (')', '}') and brackets:
                brackets.pop()
            
            if token == '{':
                parts.append('{\n')
            elif token == '}':
                parts.append('\n}')
            elif token == ';' and (not brackets or brackets[-1] != '('):
                # Pas de coupure dans l'en-tête d'un for (;;)
                parts.append(';\n')
            else:
                parts.append(token)
        
        # Indenter le code
        formatted = self._indent_code(''.join(parts))
        
        # Supprimer les lignes vides ajoutées par le découpage
        formatted = re.sub(r'\n\s*\n+', '\n', formatted)
        
        return formatted.strip()
    
    def _indent_code(self, content: str) -> str:
        """Ajoute une indentation au code JavaScript"""
        lines = content.split('\n')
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
        
        return '\n'.join(indented_lines)
    
    def _minify(self, content: str) -> str:
        """Minifie le code JavaScript"""
        
        parts = []
        code = ''
        
        for token in self._TOKENS.findall(content) + ['']:
            if len(token) == 1:
                code += token
                continue
            if token.startswith(('//', '/*')):
                # Supprimer les commentaires
                code += ' '
                continue
            
            # Supprimer les espaces inutiles, en gardant les retours à la ligne
            # qui peuvent servir de fin d'instruction
            code = re.sub(r'[ \t\r]*\n\s*', '\n', code)
            code = re.sub(r'[ \t\r]+', ' ', code)
            code = re.sub(r'([{(\[;,=])\s+', r'\1', code)
            code = re.sub(r'\s+([})\];,=])', r'\1', code)
            parts.append(code)
            parts.append(token)
            code = ''
        
        return ''.join(parts).strip()
    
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
        
        return "\n".join(report_lines)
    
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
        
        return "\n".join(lines)
    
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

