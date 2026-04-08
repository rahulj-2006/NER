import spacy
from spacy import displacy
import pandas as pd

class NEREngine:
    def __init__(self, model_name="en_core_web_sm"):
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            # If model is not found, we should ideally handle it or log it
            # But we just downloaded it, so it should be there.
            raise Exception(f"Model {model_name} not found. Please install it with 'python -m spacy download {model_name}'")

    def process_text(self, text):
        doc = self.nlp(text)
        
        # Extract entities for the table and stats
        entities = []
        for ent in doc.ents:
            entities.append({
                "text": ent.text,
                "label": ent.label_,
                "start": ent.start_char,
                "end": ent.end_char
            })
            
        # Get frequency stats
        if entities:
            df = pd.DataFrame(entities)
            counts = df['label'].value_counts().to_dict()
            entity_freq = df.groupby(['text', 'label']).size().reset_index(name='count')
            entity_freq = entity_freq.sort_values(by='count', ascending=False).to_dict('records')
        else:
            counts = {}
            entity_freq = []

        # Generate HTML with highlighting
        # We'll use a custom color mapping as requested:
        # Person -> Blue, Location (GPE/LOC) -> Green, Organization -> Orange
        options = {
            "ents": ["PERSON", "GPE", "LOC", "ORG"],
            "colors": {
                "PERSON": "#3b82f6",     # Blue
                "GPE": "#10b981",        # Green
                "LOC": "#10b981",        # Green
                "ORG": "#f59e0b"         # Orange
            }
        }
        
        highlighted_html = displacy.render(doc, style="ent", options=options, page=False)
        
        return {
            "original_text": text,
            "highlighted_html": highlighted_html,
            "entities": entities,
            "counts": counts,
            "entity_freq": entity_freq
        }

if __name__ == "__main__":
    # Quick test
    engine = NEREngine()
    test_text = "Apple is looking at buying U.K. startup for $1 billion. Tim Cook is happy."
    result = engine.process_text(test_text)
    print(result['counts'])
