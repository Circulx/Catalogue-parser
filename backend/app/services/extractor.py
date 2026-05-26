from fastapi import UploadFile
from PIL import Image
import pytesseract
import io
import pypdf
from services.llm import LLMService

try:
    pytesseract.get_tesseract_version()
    HAS_OCR = True
except:
    HAS_OCR = False
    print("WARNING: Tesseract not found. OCR will not work.")

class ExtractorService:
    @staticmethod
    async def process_file(file: UploadFile):
        content = ""
        filename = file.filename.lower()
        
        if filename.endswith(".txt") or filename.endswith(".json"):
            # Text based
            content_bytes = await file.read()
            content = content_bytes.decode('utf-8')
        
        elif filename.endswith((".png", ".jpg", ".jpeg")):
            # Image based -> OCR
            if HAS_OCR:
                try:
                    image_data = await file.read()
                    image = Image.open(io.BytesIO(image_data))
                    content = pytesseract.image_to_string(image)
                except Exception as e:
                    print(f"OCR Error: {e}")
                    content = "Error reading image."
            else:
                content = "OCR not available on server."
        
        elif filename.endswith(".pdf"):
            try:
                import fitz  # PyMuPDF
                
                content_bytes = await file.read()
                # PyMuPDF expects bytes or filename
                pdf_document = fitz.open(stream=content_bytes, filetype="pdf")
                
                text = ""
                saved_pdf_images = []
                
                print(f"DEBUG: Processing PDF with PyMuPDF. Total pages: {len(pdf_document)}")
                
                import os
                import uuid
                
                # Setup static path
                backend_app_services_dir = os.path.dirname(os.path.abspath(__file__))
                backend_app_dir = os.path.dirname(backend_app_services_dir)
                backend_dir = os.path.dirname(backend_app_dir)
                root_dir = os.path.dirname(backend_dir)
                static_path = os.path.join(root_dir, "frontend", "public", "generated_images")
                os.makedirs(static_path, exist_ok=True)

                for i, page in enumerate(pdf_document):
                    # 1. Try generic text extraction first
                    page_text = page.get_text()
                    
                    # 2. If text is sparse, Render the FULL page as an image
                    if len(page_text.strip()) < 50:
                        if HAS_OCR:
                            print(f"DEBUG: Page {i} seems scanned (text len={len(page_text.strip())}). Rendering full page for OCR...")
                            
                            # Render page to image (pixmap) at 2KB/s resolution (zoom=2) for better OCR
                            matrix = fitz.Matrix(2, 2) 
                            pix = page.get_pixmap(matrix=matrix)
                            
                            # Convert to PIL Image for Tesseract
                            img_data = pix.tobytes("png")
                            pil_image = Image.open(io.BytesIO(img_data))
                            
                            # Run OCR on the FULL page
                            ocr_text = pytesseract.image_to_string(pil_image)
                            print(f"DEBUG: OCR extracted {len(ocr_text)} chars from rendered page {i}")
                            page_text += "\n" + ocr_text
                            
                            # Save this rendered page as the product image
                            new_filename = f"{uuid.uuid4()}.png"
                            save_path = os.path.join(static_path, new_filename)
                            
                            # pix.save(save_path) # native fitz save
                            # OR write bytes
                            with open(save_path, "wb") as f:
                                f.write(img_data)
                                
                            saved_pdf_images.append(f"/generated_images/{new_filename}")
                            
                        else:
                            page_text += "\n [OCR Not Available]"
                    
                    text += f"\n--- PAGE {i+1} ---\n{page_text}\n"

                content = text
                print(f"DEBUG: Final extracted text length: {len(content)}")
                # print(f"DEBUG: Text preview: {content[:500]}")
                
            except ImportError:
                 print("ERROR: PyMuPDF (fitz) not installed. Please pip install pymupdf.")
                 content = "Error: PyMuPDF library missing."
            except Exception as e:
                print(f"PDF Error: {e}")
                content = "Error reading PDF file."

        # Pass extracted content to LLM
        extracted_data = LLMService.extract_product_data(content)
        
        # If the input file was an image, we should save it and associate it with the product(s)
        if filename.endswith((".png", ".jpg", ".jpeg")):
             try:
                # Reset file cursor
                await file.seek(0)
                image_content = await file.read()
                
                import os
                import uuid
                
                # Use same static path logic as image_gen (or shared util if available)
                # Going up from backend/app/services -> backend/app -> backend -> .. -> frontend
                # Actually, let's look at main.py logic: BASE_DIR/frontend/public/generated_images
                # __file__ is backend/app/services/extractor.py
                
                # Standardize on 'generated_images' folder in frontend public
                backend_app_services_dir = os.path.dirname(os.path.abspath(__file__))
                backend_app_dir = os.path.dirname(backend_app_services_dir)
                backend_dir = os.path.dirname(backend_app_dir)
                root_dir = os.path.dirname(backend_dir) # d:\ind2B_catalog
                
                static_path = os.path.join(root_dir, "frontend", "public", "generated_images")
                os.makedirs(static_path, exist_ok=True)
                
                # unique name
                new_filename = f"{uuid.uuid4()}{os.path.splitext(filename)[1]}"
                save_path = os.path.join(static_path, new_filename)
                
                with open(save_path, "wb") as f:
                    f.write(image_content)
                
                public_url = f"/generated_images/{new_filename}"
                print(f"DEBUG: Saved uploaded catalogue image to {public_url}")
                
                # Assign to products if they don't have an image
                for p in extracted_data.get("products", []):
                    if not p.get("image_url"):
                         p["image_url"] = public_url
                         
             except Exception as e:
                print(f"Error saving uploaded image: {e}")
        
        # If we have saved images from PDF extraction, use them
        if 'saved_pdf_images' in locals() and saved_pdf_images:
             products = extracted_data.get("products", [])
             img_idx = 0
             for p in products:
                 if not p.get("image_url") and img_idx < len(saved_pdf_images):
                     p["image_url"] = saved_pdf_images[img_idx]
                     # If we have more images than products, we just use the next one for next product
                     # If we have more products than images, last products get nothing (or we could reuse?)
                     img_idx += 1

        return extracted_data
