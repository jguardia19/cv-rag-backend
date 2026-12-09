from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)

imagen = Image.open("rasuradora.png")

texto = pytesseract.image_to_string(imagen, lang="spa")

print(texto)