import re
import logging
from presidio_analyzer import AnalyzerEngine
from presidio_anonymizer import AnonymizerEngine

logger = logging.getLogger(__name__)

# Initialisation
analyzer = AnalyzerEngine()
anonymizer = AnonymizerEngine()

# 🛡️ Regex robuste pour les cartes bancaires (13 à 16 chiffres, avec ou sans espaces)
CARD_REGEX = re.compile(r'\b(?:\d[ -]*?){13,16}\b')

def anonymiser_donnees_sensibles(texte: str) -> str:
    """
    Détecte et masque les PII.
    Utilise une Regex pour les cartes (imparable) puis Presidio pour le reste.
    """
    # 1. D'ABORD LA REGEX (Si Presidio plante, la carte est déjà masquée)
    texte_masque = CARD_REGEX.sub("<CREDIT_CARD>", texte)

    # 2. ENSUITE PRESIDIO (Emails, Téléphones)
    try:
        results = analyzer.analyze(
            text=texte_masque,
            language="en", 
            entities=["EMAIL_ADDRESS", "PHONE_NUMBER", "IBAN_CODE"]
        )
        
        anonymized_result = anonymizer.anonymize(
            text=texte_masque,
            analyzer_results=results
        )
        
        texte_masque = anonymized_result.text
        
        if texte_masque != texte:
            logger.info("🛡️ Données PII masquées avec succès (Regex + Presidio).")
            
        return texte_masque
    except Exception as e:
        logger.error(f"🚨 Erreur Presidio : {e}. Mais la Regex a fait son travail.")
        return texte_masque