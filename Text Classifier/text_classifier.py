from transformers import pipeline

print("Loading NLP text classification model")
text_classifier = pipeline(
    "text-classification", 
    model="unitary/toxic-bert", 
    top_k=None 
)

def analyze_text_nsfw(text_data):
    """
    Analyzes extracted text for NSFW/Toxicity using a CHUNKING approach.
    Returns a dictionary with the boolean verdict and highest confidence score.
    """
    meta_desc = text_data["metadata"].get("description", "")
    all_text = [meta_desc] + text_data["headings"] + text_data["paragraphs"]
    
    combined_text = " ".join(all_text).strip()
    
    if not combined_text:
        return {"is_nsfw": False, "confidence": 0.0, "detailed_scores": {}}

    # Lower chunk size (1500 chars) to be safer with token limits
    chunk_size = 1500
    
    # Split the long string into a list of smaller strings (chunks)
    chunks = [combined_text[i:i + chunk_size] for i in range(0, len(combined_text), chunk_size)]
    
    highest_nsfw_score = 0.0
    highest_detailed_scores = {}
    harmful_labels = ['toxic', 'severe_toxic', 'obscene', 'threat', 'insult', 'identity_hate']

    print(f"Processing text in {len(chunks)} chunk(s)...")

    # Loop through each piece of text
    for chunk in chunks:
        try:
            # ---> THE FIX: Pass truncation rules directly into the pipeline! <---
            results = text_classifier(chunk, truncation=True, max_length=512)
            
            scores = {item['label']: item['score'] for item in results[0]}
            
            # Find the max score for this specific chunk
            chunk_max_score = max([scores[label] for label in harmful_labels if label in scores])
            
            # If this chunk is more toxic/NSFW than previous ones, update our record
            if chunk_max_score > highest_nsfw_score:
                highest_nsfw_score = chunk_max_score
                highest_detailed_scores = scores
                
        except Exception as e:
            print(f"Error during text classification on a chunk: {e}")
            continue

    # Set the final verdict based on the single worst chunk found
    threshold = 0.70
    is_nsfw = highest_nsfw_score >= threshold
    
    return {
        "is_nsfw": bool(is_nsfw),
        "confidence": round(highest_nsfw_score, 4),
        "detailed_scores": highest_detailed_scores
    }