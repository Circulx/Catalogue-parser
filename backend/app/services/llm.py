import os
import json
from groq import Groq
from utils.constants import EXTRACTION_SYSTEM_PROMPT, CHAT_SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

client = Groq(
    api_key=os.environ.get("GROQ_API_KEY"),
)

class LLMService:
    @staticmethod
    def extract_product_data(text_content: str):
        try:
            completion = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[
                    {"role": "system", "content": EXTRACTION_SYSTEM_PROMPT},
                    {"role": "user", "content": f"Extract products from this content: {text_content}"}
                ],
                response_format={"type": "json_object"},
                temperature=0
            )
            raw_content = completion.choices[0].message.content
            print(f"DEBUG: LLM Response: {raw_content}")
            return json.loads(raw_content)
        except Exception as e:
            print(f"LLM Extraction Error: {e}")
            return {"products": []}

    @staticmethod
    def generate_chat_response(product_context: dict, missing_fields: list, user_message: str):
        try:
            prompt = f"""
            Context: The user is editing Product: {product_context.get('title', 'Unknown')}.
            Current Data: {json.dumps(product_context)}
            Missing Fields: {', '.join(missing_fields)}
            User Last Message: "{user_message}"
            
            Task: {
                'Ask for ' + ', '.join(missing_fields) if missing_fields else 'Confirm the product is ready.'
            }
            """
            
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": CHAT_SYSTEM_PROMPT},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7
            )
            return completion.choices[0].message.content
        except Exception as e:
            print(f"LLM Chat Error: {e}")
            return "I'm having trouble connecting to my brain. Please try again."

    @staticmethod
    def extract_fields_from_chat(user_input: str, missing_fields: list):
        """
        Extracts specific fields from user chat response to fill missing data.
        """
        system_prompt = f"""
        You are helping to fill in missing product details.
        The following fields are currently marked as MISSING: {', '.join(missing_fields)}.
        
        Extract the values from the user's message.
        CRITICAL: matching the keys EXACTLY to the names in the 'MISSING' list above.
        - Example: If missing is "Power/Voltage" and user says "Power is 5kW", return {{"specifications": {{"Power/Voltage": "5kW"}}}}. Do NOT return "Power".
        - Example: If missing is "Warranty" and user says "2 years guarantee", return {{"specifications": {{"Warranty": "2 years"}}}}.
        
        Return a JSON object with keys matching the Product Schema rules:
        1. If the field is 'title', 'brand', 'sku', 'description', 'original_price', 'discounted_price', 'stock_quantity': use that key at the top level.
        2. For ANY other field (e.g. Size, Color, Warranty, Material, Dimensions), YOU MUST put it inside a "specifications" dictionary.
        
        Example Output:
        {{
            "brand": "Nike",
            "specifications": {{
                "Size": "L",
                "Power/Voltage": "5kW"
            }}
        }}
        """
        try:
            completion = client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_input}
                ],
                response_format={"type": "json_object"},
                temperature=0
            )
            return json.loads(completion.choices[0].message.content)
        except Exception:
            return {}
