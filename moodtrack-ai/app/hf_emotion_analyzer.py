# Hugging Face transformer model for emotion detection
# This is the "smart" version using deep learning

from typing import Tuple, Optional

try:
    from transformers import pipeline
    hfAvailable = True
except ImportError:
    hfAvailable = False
    pipeline = None

from .emotion_analyzer import detect_emotion_rule_based

# cache the model so we dont reload it every time
emotionPipeline = None


def loadEmotionPipeline():
    global emotionPipeline
    
    if emotionPipeline is not None:
        return emotionPipeline
    
    if not hfAvailable:
        print("WARNING: transformers not available, using rule-based instead")
        return None
    
    try:
        # using j-hartmann's emotion model from hugging face
        # it can detect: anger, disgust, fear, joy, neutral, sadness, surprise
        emotionPipeline = pipeline(
            "text-classification",
            model="j-hartmann/emotion-english-distilroberta-base",
            return_all_scores=True
        )
        print("✓ HuggingFace model loaded!")
        return emotionPipeline
    except Exception as e:
        print(f"WARNING: couldnt load HF model: {e}")
        print("falling back to rule-based")
        return None


def detect_emotion_hf(text: str) -> Tuple[str, float]:
    # tries to use the transformer model, falls back if it fails
    modelPipeline = loadEmotionPipeline()
    
    if modelPipeline is None:
        return detect_emotion_rule_based(text)
    
    try:
        # model has a 512 token limit so we truncate
        textTruncated = text[:512] if len(text) > 512 else text
        
        results = modelPipeline(textTruncated)
        
        # get all emotion scores and pick the highest one
        allEmotions = results[0]
        bestEmotion = max(allEmotions, key=lambda x: x['score'])
        
        emotionLabel = bestEmotion['label'].lower()
        emotionScore = round(bestEmotion['score'], 2)
        
        return (emotionLabel, emotionScore)
        
    except Exception as e:
        print(f"ERROR in HF detection: {e}")
        print("falling back to rule-based")
        return detect_emotion_rule_based(text)

