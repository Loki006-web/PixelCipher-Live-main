from PIL import Image
import io

# Data khatam hone ka nishan (Delimiter)
DELIMITER = "#####"

def text_to_bin(text):
    """Text ko Binary (010101) me badalta hai"""
    return ''.join(format(ord(char), '08b') for char in text)

def bin_to_text(binary):
    """Binary ko wapas Text me badalta hai"""
    all_bytes = [binary[i:i+8] for i in range(0, len(binary), 8)]
    decoded_chars = []
    for byte in all_bytes:
        decoded_chars.append(chr(int(byte, 2)))
    return ''.join(decoded_chars)

def hide_data(image_path, secret_data, output_path):
    """
    Image ke andar encrypted data chhupata hai.
    """
    # Image open karo
    image = Image.open(image_path).convert("RGB") # PNG/JPG sabko RGB banao
    pixels = image.load()
    
    # Data me delimiter jodo taaki end point pata chale
    full_data = secret_data + DELIMITER
    binary_data = text_to_bin(full_data)
    data_len = len(binary_data)
    
    width, height = image.size
    data_index = 0
    
    # Har pixel par loop chalao
    for y in range(height):
        for x in range(width):
            if data_index < data_len:
                r, g, b = pixels[x, y]
                
                # Logic: Pixel ki LSB (Least Significant Bit) badal do
                # Agar bit 0 hai to even banao, 1 hai to odd banao
                
                # Red Pixel modify
                if data_index < data_len:
                    r = (r & ~1) | int(binary_data[data_index])
                    data_index += 1
                
                # Green Pixel modify
                if data_index < data_len:
                    g = (g & ~1) | int(binary_data[data_index])
                    data_index += 1
                
                # Blue Pixel modify
                if data_index < data_len:
                    b = (b & ~1) | int(binary_data[data_index])
                    data_index += 1
                
                pixels[x, y] = (r, g, b)
            else:
                break
        if data_index >= data_len:
            break
            
    image.save(output_path)
    return True

def reveal_data(image_path):
    """
    Image se chhipa hua data nikalta hai.
    """
    image = Image.open(image_path).convert("RGB")
    pixels = image.load()
    
    binary_data = ""
    width, height = image.size
    
    for y in range(height):
        for x in range(width):
            r, g, b = pixels[x, y]
            
            # RGB channels se last bit nikalo
            binary_data += str(r & 1)
            binary_data += str(g & 1)
            binary_data += str(b & 1)
            
    # Binary ko text me convert karne ki koshish karo
    # Hum 8-8 bits ke chunks check karenge jab tak Delimiter na mile
    
    all_bytes = [binary_data[i:i+8] for i in range(0, len(binary_data), 8)]
    decoded_string = ""
    
    for byte in all_bytes:
        try:
            char = chr(int(byte, 2))
            decoded_string += char
            # Check karo kya delimiter mil gaya?
            if decoded_string.endswith(DELIMITER):
                return decoded_string[:-len(DELIMITER)] # Delimiter hata kar data do
        except:
            continue
            
    return None # Agar kuch nahi mila