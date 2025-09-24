#!/usr/bin/env python3
"""
MaitreD-AI: Multilingual Restaurant Assistant for Serving Staff
"""

import json
import re
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
from dataclasses import dataclass, asdict

@dataclass
class OrderItem:
    name: str
    quantity: int
    modifiers: List[str]
    confidence: float

@dataclass
class StructuredOrder:
    items: List[OrderItem]
    special_requests: str
    order_confidence: float

@dataclass
class Translation:
    text: str
    target_language: str
    confidence: float

@dataclass
class Upsell:
    id: str
    text: str
    reason: str
    confidence: float

@dataclass
class PeakForecast:
    date: str
    predicted_peak_start: str
    predicted_peak_end: str
    expected_rate_per_hour: int
    confidence: float

@dataclass
class MaitreDResponse:
    intent: str
    language: str
    structured_order: Optional[StructuredOrder] = None
    translation: Optional[Translation] = None
    upsells: Optional[List[Upsell]] = None
    peak_forecast: Optional[PeakForecast] = None
    meta: Optional[Dict] = None

class MaitreDAI:
    def __init__(self, staff_language: str = "en"):
        self.staff_language = staff_language
        self.version = "v0.1"
        
        # Language detection patterns
        self.language_patterns = {
            "es": ["quiero", "necesito", "por favor", "gracias", "hola", "mesa", "cuenta"],
            "fr": ["je voudrais", "s'il vous plaît", "merci", "bonjour", "table", "addition"],
            "de": ["ich möchte", "bitte", "danke", "hallo", "tisch", "rechnung"],
            "it": ["vorrei", "per favore", "grazie", "ciao", "tavolo", "conto"],
            "en": ["want", "need", "please", "thank", "hello", "table", "check"]
        }
        
        # Common menu items and modifiers (including translated terms)
        self.menu_items = {
            "burger": ["hamburger", "cheeseburger", "burger", "burgers"],
            "pizza": ["pizza", "pizzas", "margherita", "pepperoni"],
            "pasta": ["spaghetti", "fettuccine", "penne", "pasta"],
            "salad": ["caesar", "garden", "greek", "salad", "salads"],
            "steak": ["ribeye", "filet", "sirloin", "steak", "steaks"],
            "chicken": ["grilled chicken", "fried chicken", "chicken"],
            "fish": ["salmon", "tuna", "cod", "fish"],
            "soup": ["tomato soup", "chicken soup", "soup", "soups"],
            "drink": ["coke", "pepsi", "water", "beer", "wine", "coffee", "tea", "drink", "drinks"],
            "fries": ["fries", "french fries", "chips"]
        }
        
        # Translation dictionaries (bidirectional)
        self.translations = {
            "es_to_en": {
                # Food items
                "hamburguesa": "burger", "hamburguesas": "burgers",
                "pizza": "pizza", "pizzas": "pizzas",
                "pasta": "pasta", "pastas": "pasta",
                "ensalada": "salad", "ensaladas": "salads",
                "bistec": "steak", "bistecs": "steaks",
                "pollo": "chicken", "pollos": "chicken",
                "pescado": "fish", "pescados": "fish",
                "sopa": "soup", "sopas": "soups",
                "bebida": "drink", "bebidas": "drinks",
                "agua": "water", "cerveza": "beer", "vino": "wine",
                "café": "coffee", "té": "tea",
                # Numbers
                "uno": "one", "una": "one", "dos": "two", "tres": "three",
                "cuatro": "four", "cinco": "five", "seis": "six",
                # Actions/verbs
                "quiero": "I want", "necesito": "I need", "me gustaría": "I would like",
                "por favor": "please", "gracias": "thank you",
                # Modifiers
                "con": "with", "sin": "without", "grande": "large", 
                "pequeño": "small", "mediano": "medium", "queso": "cheese",
                "papas": "fries", "patatas": "fries"
            },
            "fr_to_en": {
                # Food items
                "hamburger": "burger", "hamburgers": "burgers",
                "pizza": "pizza", "pizzas": "pizzas",
                "pâtes": "pasta", "salade": "salad", "salades": "salads",
                "steak": "steak", "steaks": "steaks",
                "poulet": "chicken", "poisson": "fish",
                "soupe": "soup", "soupes": "soups",
                "boisson": "drink", "boissons": "drinks",
                "eau": "water", "bière": "beer", "vin": "wine",
                "café": "coffee", "thé": "tea",
                # Numbers
                "un": "one", "une": "one", "deux": "two", "trois": "three",
                "quatre": "four", "cinq": "five", "six": "six",
                # Actions/verbs
                "je voudrais": "I would like", "j'aimerais": "I would like",
                "s'il vous plaît": "please", "merci": "thank you",
                # Modifiers
                "avec": "with", "sans": "without", "grand": "large",
                "petit": "small", "moyen": "medium", "fromage": "cheese",
                "frites": "fries"
            },
            "de_to_en": {
                # Food items
                "hamburger": "burger", "pizza": "pizza", "nudeln": "pasta",
                "salat": "salad", "steak": "steak", "hähnchen": "chicken",
                "fisch": "fish", "suppe": "soup", "getränk": "drink",
                "wasser": "water", "bier": "beer", "wein": "wine",
                # Numbers
                "ein": "one", "eine": "one", "zwei": "two", "drei": "three",
                # Actions
                "ich möchte": "I would like", "bitte": "please", "danke": "thank you",
                # Modifiers
                "mit": "with", "ohne": "without", "groß": "large", "klein": "small"
            },
            "it_to_en": {
                # Food items
                "hamburger": "burger", "pizza": "pizza", "pasta": "pasta",
                "insalata": "salad", "bistecca": "steak", "pollo": "chicken",
                "pesce": "fish", "zuppa": "soup", "bevanda": "drink",
                "acqua": "water", "birra": "beer", "vino": "wine",
                # Numbers
                "uno": "one", "una": "one", "due": "two", "tre": "three",
                # Actions
                "vorrei": "I would like", "per favore": "please", "grazie": "thank you",
                # Modifiers
                "con": "with", "senza": "without", "grande": "large", "piccolo": "small"
            }
        }
        
        # Upsell suggestions
        self.upsell_templates = {
            "burger": ["Add fries for $3?", "Upgrade to premium cheese?", "Try our signature sauce?"],
            "pizza": ["Extra cheese for $2?", "Add garlic bread?", "Upgrade to large size?"],
            "pasta": ["Add grilled chicken?", "Try our house salad?", "Garlic bread on the side?"],
            "salad": ["Add protein for $4?", "Try our house dressing?", "Add avocado for $2?"],
            "drink": ["Try our dessert special?", "Add appetizer?", "Upgrade to premium?"]
        }

    def detect_language(self, text: str) -> tuple[str, float]:
        """Detect language from text with confidence score"""
        text_lower = text.lower()
        scores = {}
        
        for lang, patterns in self.language_patterns.items():
            score = sum(1 for pattern in patterns if pattern in text_lower)
            if score > 0:
                scores[lang] = score / len(patterns)
        
        if not scores:
            return "en", 0.3  # Default to English with low confidence
        
        best_lang = max(scores, key=scores.get)
        confidence = min(scores[best_lang] * 2, 1.0)  # Scale confidence
        
        return best_lang, confidence

    def parse_order(self, text: str) -> StructuredOrder:
        """Parse order text into structured format"""
        items = []
        special_requests = ""
        
        text_lower = text.lower()
        
        # Enhanced quantity patterns including word numbers
        quantity_patterns = [
            r'(\d+)\s+([a-zA-Z\s]+)',
            r'(one|two|three|four|five|six|seven|eight|nine|ten|dos|tres|cuatro|cinco|deux|trois|quatre|cinq)\s+([a-zA-Z\s]+)',
        ]
        
        word_to_num = {
            "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
            "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
            "dos": 2, "tres": 3, "cuatro": 4, "cinco": 5,
            "deux": 2, "trois": 3, "quatre": 4, "cinq": 5
        }
        
        found_items = []
        used_positions = set()  # Track which parts of text we've already processed
        
        # Check for menu items
        for category, item_names in self.menu_items.items():
            for item_name in item_names:
                if item_name in text_lower:
                    # Find position of this item
                    item_pos = text_lower.find(item_name)
                    if item_pos in used_positions:
                        continue
                    
                    quantity = 1
                    modifiers = []
                    
                    # Look for quantity before the item
                    text_before = text_lower[:item_pos].strip()
                    quantity_found = False
                    
                    for pattern in quantity_patterns:
                        matches = re.findall(pattern, text_lower)
                        for match in matches:
                            qty_str, item_part = match
                            if item_name in item_part or any(name in item_part for name in item_names):
                                try:
                                    quantity = int(qty_str)
                                    quantity_found = True
                                except ValueError:
                                    quantity = word_to_num.get(qty_str, 1)
                                    quantity_found = True
                                break
                        if quantity_found:
                            break
                    
                    # Look for modifiers
                    modifier_keywords = {
                        "with": ["with", "con", "avec", "mit"],
                        "without": ["without", "no", "sin", "sans", "ohne"],
                        "cheese": ["cheese", "queso", "fromage", "käse"],
                        "large": ["large", "grande", "grand", "groß"],
                        "medium": ["medium", "mediano", "moyen", "mittel"],
                        "small": ["small", "pequeño", "petit", "klein"]
                    }
                    
                    for mod_type, keywords in modifier_keywords.items():
                        for keyword in keywords:
                            if keyword in text_lower:
                                if mod_type in ["large", "medium", "small"]:
                                    modifiers.append(mod_type)
                                elif mod_type == "cheese" and any(w in text_lower for w in modifier_keywords["with"]):
                                    modifiers.append("with cheese")
                                elif mod_type == "cheese" and any(w in text_lower for w in modifier_keywords["without"]):
                                    modifiers.append("no cheese")
                                break
                    
                    confidence = 0.9 if quantity_found else 0.8
                    if modifiers:
                        confidence = min(confidence + 0.1, 1.0)
                    
                    found_items.append(OrderItem(
                        name=category,  # Use category name for consistency
                        quantity=quantity,
                        modifiers=modifiers,
                        confidence=confidence
                    ))
                    
                    # Mark this position as used
                    for i in range(item_pos, item_pos + len(item_name)):
                        used_positions.add(i)
                    break
        
        # Extract special requests
        special_keywords = ["allergy", "allergic", "no", "without", "extra", "special", "note", "sin", "sans", "ohne"]
        for keyword in special_keywords:
            if keyword in text_lower:
                words = text_lower.split()
                if keyword in words:
                    idx = words.index(keyword)
                    start = max(0, idx - 1)
                    end = min(len(words), idx + 3)
                    special_requests = " ".join(words[start:end])
                    break
        
        order_confidence = 0.9 if found_items else 0.3
        
        return StructuredOrder(
            items=found_items,
            special_requests=special_requests,
            order_confidence=order_confidence
        )

    def translate_text(self, text: str, source_lang: str, target_lang: str) -> Translation:
        """Translate text between languages"""
        if source_lang == target_lang:
            return Translation(text=text, target_language=target_lang, confidence=1.0)
        
        # Get translation dictionary key
        dict_key = f"{source_lang}_to_{target_lang}"
        
        if dict_key not in self.translations:
            # Return original text if no translation available
            return Translation(text=text, target_language=target_lang, confidence=0.3)
        
        translation_dict = self.translations[dict_key]
        text_lower = text.lower()
        translated_parts = []
        confidence_scores = []
        
        # Split text into words and punctuation
        words = re.findall(r'\w+|[^\w\s]', text_lower)
        
        i = 0
        while i < len(words):
            translated = False
            
            # Try to match multi-word phrases first (up to 3 words)
            for phrase_len in range(3, 0, -1):
                if i + phrase_len <= len(words):
                    phrase = " ".join(words[i:i+phrase_len])
                    if phrase in translation_dict:
                        translated_parts.append(translation_dict[phrase])
                        confidence_scores.append(0.9)
                        i += phrase_len
                        translated = True
                        break
            
            if not translated:
                word = words[i]
                if word in translation_dict:
                    translated_parts.append(translation_dict[word])
                    confidence_scores.append(0.8)
                elif word.isalpha():  # Only keep alphabetic words, skip punctuation
                    translated_parts.append(word)
                    confidence_scores.append(0.3)
                else:
                    translated_parts.append(word)  # Keep punctuation as is
                    confidence_scores.append(1.0)
                i += 1
        
        # Calculate overall confidence
        if confidence_scores:
            avg_confidence = sum(confidence_scores) / len(confidence_scores)
        else:
            avg_confidence = 0.3
        
        translated_text = " ".join(translated_parts)
        
        # Clean up extra spaces around punctuation
        translated_text = re.sub(r'\s+([,.!?])', r'\1', translated_text)
        translated_text = re.sub(r'\s+', ' ', translated_text).strip()
        
        return Translation(
            text=translated_text,
            target_language=target_lang,
            confidence=min(avg_confidence, 1.0)
        )

    def generate_upsells(self, order: StructuredOrder) -> List[Upsell]:
        """Generate upsell suggestions based on order"""
        upsells = []
        
        for item in order.items:
            # Find category for item
            category = None
            for cat, items in self.menu_items.items():
                if item.name in items:
                    category = cat
                    break
            
            if category and category in self.upsell_templates:
                templates = self.upsell_templates[category]
                for i, template in enumerate(templates[:3]):  # Max 3 upsells
                    upsells.append(Upsell(
                        id=f"{category}_{i+1}",
                        text=template,
                        reason=f"Complements {item.name}",
                        confidence=0.8
                    ))
                break  # Only upsell for first item to keep it simple
        
        return upsells[:3]  # Limit to 3 upsells

    def predict_peak_times(self, date: str = None) -> PeakForecast:
        """Predict peak times for given date"""
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Simple heuristic based on day of week
        date_obj = datetime.strptime(date, "%Y-%m-%d")
        day_of_week = date_obj.weekday()  # 0 = Monday
        
        if day_of_week < 5:  # Weekday
            peak_start = "12:00"
            peak_end = "14:00"
            rate = 25
        else:  # Weekend
            peak_start = "18:00"
            peak_end = "21:00"
            rate = 40
        
        return PeakForecast(
            date=date,
            predicted_peak_start=peak_start,
            predicted_peak_end=peak_end,
            expected_rate_per_hour=rate,
            confidence=0.7
        )

    def process_request(self, text: str, intent: str = None) -> str:
        """Main processing function that returns JSON response"""
        start_time = time.time()
        
        # Detect language
        detected_lang, lang_confidence = self.detect_language(text)
        
        # Determine intent if not provided
        if not intent:
            if any(word in text.lower() for word in ["order", "want", "need", "quiero", "necesito"]):
                intent = "parse_order"
            elif any(word in text.lower() for word in ["translate", "what does", "mean"]):
                intent = "translate_order"
            elif any(word in text.lower() for word in ["suggest", "recommend", "upsell"]):
                intent = "upsell_suggestions"
            elif any(word in text.lower() for word in ["busy", "peak", "forecast", "predict"]):
                intent = "predict_peak"
            else:
                intent = "parse_order"  # Default
        
        response = MaitreDResponse(
            intent=intent,
            language=detected_lang
        )
        
        # Process based on intent
        if intent == "parse_order":
            # Translate if needed
            if detected_lang != self.staff_language:
                translation = self.translate_text(text, detected_lang, self.staff_language)
                response.translation = translation
                text_to_parse = translation.text
            else:
                text_to_parse = text
            
            # Parse order
            structured_order = self.parse_order(text_to_parse)
            response.structured_order = structured_order
            
            # Generate upsells
            if structured_order.items:
                upsells = self.generate_upsells(structured_order)
                response.upsells = upsells
        
        elif intent == "translate_order":
            translation = self.translate_text(text, detected_lang, self.staff_language)
            response.translation = translation
        
        elif intent == "upsell_suggestions":
            # Parse order first to generate relevant upsells
            structured_order = self.parse_order(text)
            upsells = self.generate_upsells(structured_order)
            response.upsells = upsells
        
        elif intent == "predict_peak":
            forecast = self.predict_peak_times()
            response.peak_forecast = forecast
        
        # Add metadata
        processing_time = int((time.time() - start_time) * 1000)
        response.meta = {
            "agent_version": self.version,
            "processing_time_ms": processing_time
        }
        
        # Convert to JSON
        return json.dumps(asdict(response), indent=None, separators=(',', ':'))

def main():
    """Example usage"""
    assistant = MaitreDAI(staff_language="en")
    
    # Test cases
    test_cases = [
        "Quiero dos hamburguesas con queso, por favor",
        "I need 3 pizzas and 2 cokes",
        "Can you suggest something to go with my pasta?",
        "When will it be busy today?"
    ]
    
    for test in test_cases:
        print(f"Input: {test}")
        result = assistant.process_request(test)
        print(f"Output: {result}")
        print("-" * 50)

if __name__ == "__main__":
    main()