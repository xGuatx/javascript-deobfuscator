#!/usr/bin/env python3
"""
JavaScript Deobfuscator - Outil CLI modulaire et scalable
pour décoder du JavaScript obfusqué dans des fichiers HTML.

Usage:
    python main.py <input_file> [options]
"""

import argparse
import sys
import os
import logging
from pathlib import Path

# Ajout du répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from js_deobfuscator.core.parser import HTMLJSParser
    from js_deobfuscator.core.decoder import DecoderEngine
    from js_deobfuscator.output.formatter import OutputFormatter
except ImportError:
    # Fallback pour les imports locaux
    sys.path.insert(0, str(Path(__file__).parent))
    from core.parser import HTMLJSParser
    from core.decoder import DecoderEngine
    from output.formatter import OutputFormatter

def setup_logging(verbose=False):
    """Configure le système de logging"""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stderr)
        ]
    )

def parse_arguments():
    """Parse les arguments de ligne de commande"""
    parser = argparse.ArgumentParser(
        description="Décodeur JavaScript obfusqué modulaire et scalable",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Exemples:
    python main.py input.html
    python main.py input.html -o output.js
    python main.py input.html -v --format pretty
    python main.py input.html --decoder xor,simple
        """
    )
    
    parser.add_argument(
        'input_file',
        help='Fichier HTML contenant du JavaScript obfusqué'
    )
    
    parser.add_argument(
        '-o', '--output',
        help='Fichier de sortie (défaut: stdout)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Mode verbeux avec logs détaillés'
    )
    
    parser.add_argument(
        '--format',
        choices=['raw', 'pretty', 'minified'],
        default='pretty',
        help='Format de sortie du code décodé'
    )
    
    parser.add_argument(
        '--decoder',
        help='Décodeurs à utiliser (séparés par des virgules)'
    )
    
    parser.add_argument(
        '--timeout',
        type=int,
        default=30,
        help='Timeout en secondes pour le décodage (défaut: 30)'
    )
    
    parser.add_argument(
        '--report',
        action='store_true',
        help='Génère un rapport détaillé du processus de décodage'
    )
    
    return parser.parse_args()

def main():
    """Fonction principale"""
    args = parse_arguments()
    
    # Configuration du logging
    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)
    
    try:
        # Vérification du fichier d'entrée
        if not os.path.exists(args.input_file):
            logger.error(f"Fichier d'entrée non trouvé: {args.input_file}")
            sys.exit(1)
        
        logger.info(f"Traitement du fichier: {args.input_file}")
        
        # Lecture du fichier d'entrée
        with open(args.input_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parsing du contenu HTML/JS
        parser = HTMLJSParser()
        js_content = parser.extract_javascript(content)
        
        if not js_content:
            # Pas de balise script : traiter le fichier comme du JavaScript brut
            js_content = content
        
        if not js_content.strip():
            logger.warning("Aucun JavaScript trouvé dans le fichier")
            sys.exit(0)
        
        logger.info(f"JavaScript extrait: {len(js_content)} caractères")
        
        # Configuration du moteur de décodage
        engine = DecoderEngine(timeout=args.timeout)
        
        if args.decoder:
            # Utilisation de décodeurs spécifiques
            decoder_names = [d.strip() for d in args.decoder.split(',')]
            engine.set_decoders(decoder_names)
        
        # Décodage du contenu
        logger.info("Début du décodage...")
        result = engine.decode_content(js_content)
        
        if result.success:
            logger.info("Décodage réussi!")
            
            # Formatage de la sortie
            formatter = OutputFormatter()
            formatted_output = formatter.format(result.decoded_content, args.format)
            
            # Écriture du résultat
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(formatted_output)
                logger.info(f"Résultat sauvegardé dans: {args.output}")
            else:
                print(formatted_output)
            
            # Génération du rapport si demandé
            if args.report:
                report_file = os.path.splitext(args.output)[0] + '_report.txt' if args.output else 'deobfuscation_report.txt'
                with open(report_file, 'w', encoding='utf-8') as f:
                    f.write(result.generate_report())
                logger.info(f"Rapport généré: {report_file}")
        
        else:
            logger.error("Échec du décodage")
            if result.error:
                logger.error(f"Erreur: {result.error}")
            sys.exit(1)
    
    except KeyboardInterrupt:
        logger.info("Interruption par l'utilisateur")
        sys.exit(0)
    except Exception as e:
        logger.error(f"Erreur inattendue: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()

