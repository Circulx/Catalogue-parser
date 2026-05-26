import os
import requests
from dotenv import load_dotenv

load_dotenv()

HF_API_KEY = os.environ.get("HUGGINGFACE_API_KEY")
HF_API_URL = "https://router.huggingface.co/hf-inference/models/stabilityai/stable-diffusion-xl-base-1.0"

class ImageGenService:
    @staticmethod
    def generate_image(prompt: str) -> str:
        
        if not HF_API_KEY:
            print("DEBUG: No HF_API_KEY found.")
            return "https://via.placeholder.com/300?text=No+API+Key"

        print(f"DEBUG: Generating image with prompt: {prompt}")
        headers = {"Authorization": f"Bearer {HF_API_KEY}"}
        payload = {"inputs": f"professional product photography, commercial b2b style, white background, {prompt}"}
        
        try:
            response = requests.post(HF_API_URL, headers=headers, json=payload)
            print(f"DEBUG: HF Response Status: {response.status_code}")
            
            if response.status_code == 200:
                # Save image
                import uuid
                filename = f"{uuid.uuid4()}.png"
                # Fix: Go up one level from 'backend' to reach 'frontend'
                static_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "..", "frontend", "public", "generated_images")
                os.makedirs(static_path, exist_ok=True)
                
                print(f"DEBUG: Saving image to {static_path}")
                
                with open(os.path.join(static_path, filename), "wb") as f:
                    f.write(response.content)
                
                return f"/generated_images/{filename}"
            else:
                print(f"HF Error Body: {response.text}")
                return "https://via.placeholder.com/300?text=Generation+Failed"
        except Exception as e:
            print(f"Image Gen Exception: {e}")
            return "https://via.placeholder.com/300?text=Error"
