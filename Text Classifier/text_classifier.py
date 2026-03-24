from transformers import pipeline
from langdetect import detect, LangDetectException
from indic_dictionary import contains_indic_abuse

# ==========================================
# Global Initialization
# ==========================================
print("Loading English NLP text classification model...")
text_classifier = pipeline(
    "text-classification", 
    model="unitary/toxic-bert", 
    top_k=None 
)

INDIC_LANGS = {
    'hi': 'Hindi', 'mr': 'Marathi', 'bn': 'Bengali', 
    'gu': 'Gujarati', 'ta': 'Tamil', 'te': 'Telugu', 
    'kn': 'Kannada', 'ml': 'Malayalam', 'pa': 'Punjabi'
}

# ==========================================
# Main Processing Function
# ==========================================
def analyze_text_nsfw(text_data):
    meta_desc = text_data.get("metadata", {}).get("description", "")
    all_text = [meta_desc] + text_data.get("headings", []) + text_data.get("paragraphs", [])
    
    combined_text = " ".join(all_text).strip()
    
    if not combined_text:
        return {"is_nsfw": False, "confidence": 0.0, "detailed_scores": {}, "language": "none"}

    # --- 1. ALWAYS Check Indic Dictionary First ---
    # This catches Romanized/Hinglish slurs before langdetect can misclassify them as Welsh!
    if contains_indic_abuse(combined_text):
        return {
            "is_nsfw": True,
            "confidence": 1.0, 
            "detailed_scores": {"reason": "Indic dictionary match"},
            "language": "Indic/Hinglish", 
            "method": "Indic Dictionary"
        }

    # --- 2. Detect Language (For clean text) ---
    try:
        lang_code = detect(combined_text)
    except LangDetectException:
        lang_code = 'unknown'

    print(f"Detected language: {lang_code}")

    # --- 3. Route: English ---
    if lang_code == 'en':
        print("Processing English text via BERT...")
        chunk_size = 1500
        chunks = [combined_text[i:i + chunk_size] for i in range(0, len(combined_text), chunk_size)]
        
        harmful_labels = ['toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate']
        highest_nsfw_score = 0.0
        highest_detailed_scores = {}

        for chunk in chunks:
            try:
                results = text_classifier(chunk, truncation=True, max_length=512)
                scores = {item['label']: item['score'] for item in results[0]}
                
                chunk_max_score = max([scores.get(label, 0.0) for label in harmful_labels])
                
                if chunk_max_score > highest_nsfw_score:
                    highest_nsfw_score = chunk_max_score
                    highest_detailed_scores = scores
                    
            except Exception as e:
                print(f"Error during chunk classification: {e}")
                continue

        threshold = 0.70
        is_nsfw = highest_nsfw_score >= threshold

        return {
            "is_nsfw": bool(is_nsfw),
            "confidence": round(highest_nsfw_score, 4),
            "detailed_scores": highest_detailed_scores,
            "language": "English",
            "method": "BERT"
        }

    # --- 4. Route: Clean Supported Indic Language (Native Script) ---
    elif lang_code in INDIC_LANGS:
        # It already passed the dictionary check at Step 1, so we know it's clean
        return {
            "is_nsfw": False,
            "confidence": 0.0,
            "detailed_scores": {},
            "language": INDIC_LANGS[lang_code],
            "method": "Indic Dictionary"
        }

    # --- 5. Route: Unsupported Language ---
    else:
        supported_list = ", ".join(list(INDIC_LANGS.values()) + ["English"])
        error_msg = f"Language unsupported. We are currently limited to the following languages: {supported_list}."
        
        print(f"Skipping: {error_msg}")
        
        return {
            "is_nsfw": False, 
            "confidence": 0.0,
            "detailed_scores": {"message": error_msg},
            "language": lang_code,
            "method": "Unsupported Language"
        }

# ==========================================
# Testing Block
# ==========================================
if __name__ == "__main__":
    print(analyze_text_nsfw({"paragraphs": ["This is a normal English sentence."]}))
    print(analyze_text_nsfw({"paragraphs": ["Tu bhenchod hai!"]})) # This will now work perfectly!
    print(analyze_text_nsfw({"paragraphs": ["Bonjour tout le monde, je suis très heureux."]}))