# MaitreD-AI

A multilingual restaurant assistant for serving staff that handles order translation, parsing, upselling, and peak time prediction.

## Features

- **Language Detection**: Automatically detects customer language (Spanish, French, German, Italian, English)
- **Order Translation**: Translates orders into staff's preferred language
- **Order Parsing**: Extracts structured menu items, quantities, and modifiers
- **Smart Upselling**: Generates contextual upsell suggestions
- **Peak Time Prediction**: Forecasts busy periods for better staffing

## Usage

```python
from maitred_ai import MaitreDAI

# Initialize with staff language
assistant = MaitreDAI(staff_language="en")

# Process customer order
result = assistant.process_request("Quiero dos hamburguesas con queso")
print(result)  # Returns JSON response
```

## JSON Response Format

```json
{
  "intent": "parse_order",
  "language": "es",
  "structured_order": {
    "items": [
      {
        "name": "burger",
        "quantity": 2,
        "modifiers": ["cheese"],
        "confidence": 0.9
      }
    ],
    "special_requests": "",
    "order_confidence": 0.9
  },
  "translation": {
    "text": "I want two burgers with cheese",
    "target_language": "en",
    "confidence": 0.8
  },
  "upsells": [
    {
      "id": "burger_1",
      "text": "Add fries for $3?",
      "reason": "Complements burger",
      "confidence": 0.8
    }
  ],
  "meta": {
    "agent_version": "v0.1",
    "processing_time_ms": 45
  }
}
```

## Installation

```bash
pip install -r requirements.txt
python maitred_ai.py
```