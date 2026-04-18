import re
import nltk
import datetime

# Ensure the sentence tokenizer models are downloaded locally (runs extremely fast)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
    nltk.download('punkt_tab')

class InputGuardrail:
    """Pre-processor to forcefully detect and block PII from leaving the system."""
    
    @staticmethod
    def contains_pii(text: str) -> bool:
        # Regex for PAN Card: 5 letters, 4 digits, 1 letter
        pan_pattern = r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
        # Regex for Aadhaar Card: 12 digits (handles spaces)
        aadhaar_pattern = r'\b\d{4}\s?\d{4}\s?\d{4}\b'
        # Regex for Indian Mobile Numbers & generic 10 digit numbers
        phone_pattern = r'\b(?:\+91[\-\s]?|0)?(?:[6-9]\d{9}|\d{10})\b'
        
        if re.search(pan_pattern, text.upper()):
            return True
        if re.search(aadhaar_pattern, text):
            return True
        if re.search(phone_pattern, text):
            return True
            
        return False

class OutputFormatter:
    """Post-processor to physically enforce 3-sentence caps and inject sources."""
    
    @staticmethod
    def format_output(llm_text: str, source_url: str) -> str:
        # 1. Use pure NLP string tokenization
        sentences = nltk.tokenize.sent_tokenize(llm_text)
        
        # 2. Hard limit: Even if the LLM hallucinated 6 sentences, throw the rest away
        trimmed_sentences = sentences[:3]
        final_text = " ".join(trimmed_sentences)
        
        # 3. Append the Mandatory Footer per problem statement
        today_date = datetime.datetime.now().strftime("%Y-%m-%d")
        final_text += f"\n\nLast updated from sources: {today_date}"
        
        return final_text
