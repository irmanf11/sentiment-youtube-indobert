import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification


class SentimentPredictor:
    """Wrapper untuk model IndoBERT hasil fine-tuning"""

    def __init__(self, model_path):
        self.device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        self.tokenizer = AutoTokenizer.from_pretrained(model_path)
        self.model = AutoModelForSequenceClassification.from_pretrained(model_path)
        self.model.to(self.device)
        self.model.eval()

        # Sesuaikan dengan urutan label saat training
        self.id2label = {0: "Positif", 1: "Negatif", 2: "Netral"}

    def predict(self, text):
        encoding = self.tokenizer(
            text,
            max_length=128,
            padding='max_length',
            truncation=True,
            return_tensors='pt'
        )

        input_ids = encoding['input_ids'].to(self.device)
        attention_mask = encoding['attention_mask'].to(self.device)

        with torch.no_grad():
            outputs = self.model(input_ids=input_ids, attention_mask=attention_mask)
            probs = torch.softmax(outputs.logits, dim=1)
            pred_class = torch.argmax(probs, dim=1).item()
            confidence = probs[0][pred_class].item()

        return {
            "label": self.id2label[pred_class],
            "confidence": round(confidence, 4)
        }


# Singleton, supaya model hanya dimuat sekali ke memory
_predictor = None


def get_predictor(model_path):
    global _predictor
    if _predictor is None:
        _predictor = SentimentPredictor(model_path)
    return _predictor
