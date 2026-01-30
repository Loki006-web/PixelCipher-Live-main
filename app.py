import os
import time
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename

# Hamare banaye hue Core Modules import karte hain
from core.crypto import generate_key_from_image, encrypt_data, decrypt_data
from core.stego import hide_data, reveal_data

app = Flask(__name__)

# Configs
UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Max 16MB Image size allowed

# Folder ensure karna
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/')
def index():
    """Main Dashboard Load karta hai"""
    return render_template('index.html')

@app.route('/encrypt', methods=['POST'])
def encrypt_route():
    """
    LOCK DATA:
    1. User se Secret Text, Cover Image (Vault), aur Key Image lega.
    2. Key Image se Password banayega.
    3. Data encrypt karke Cover Image me chhupayega.
    4. Nayi 'Stego Image' download karwayega.
    """
    try:
        # 1. Inputs Check
        if 'cover_image' not in request.files or 'key_image' not in request.files:
            return jsonify({'error': 'Both Vault Image and Key Image are required!'}), 400
            
        cover_file = request.files['cover_image']
        key_file = request.files['key_image']
        secret_text = request.form.get('secret_text')

        if not secret_text:
            return jsonify({'error': 'Secret Message cannot be empty!'}), 400

        # 2. Files Save (Temporary) with Timestamp to avoid collision
        timestamp = int(time.time())
        cover_filename = f"cover_{timestamp}_{secure_filename(cover_file.filename)}"
        key_filename = f"key_{timestamp}_{secure_filename(key_file.filename)}"
        
        cover_path = os.path.join(app.config['UPLOAD_FOLDER'], cover_filename)
        key_path = os.path.join(app.config['UPLOAD_FOLDER'], key_filename)
        
        cover_file.save(cover_path)
        key_file.save(key_path)

        # 3. Generate Crypto Key from Key Image
        with open(key_path, 'rb') as f:
            key_bytes = f.read()
            aes_key = generate_key_from_image(key_bytes)

        # 4. Encrypt Data (AES-256)
        encrypted_payload = encrypt_data(aes_key, secret_text)

        # 5. Hide Encrypted Data in Image
        output_filename = f"LOCKED_{timestamp}.png" # PNG zaroori hai (Lossless)
        output_path = os.path.join(app.config['UPLOAD_FOLDER'], output_filename)
        
        success = hide_data(cover_path, encrypted_payload, output_path)

        if success:
            # Cleanup: Key aur Original cover ko delete kar sakte hain security ke liye
            # os.remove(key_path)
            # os.remove(cover_path)
            
            # File download karwao
            return send_file(output_path, as_attachment=True, download_name=output_filename)
        else:
            return jsonify({'error': 'Failed to hide data. Image might be too small.'}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/decrypt', methods=['POST'])
def decrypt_route():
    """
    UNLOCK DATA:
    1. User se Locked Image aur Key Image lega.
    2. Key Image se wapas wahi password banayega.
    3. Locked Image se encrypted text nikalega.
    4. Decrypt karke Original Message dikhayega.
    """
    try:
        if 'stego_image' not in request.files or 'key_image' not in request.files:
            return jsonify({'error': 'Both Locked Image and Key Image are required!'}), 400
            
        stego_file = request.files['stego_image']
        key_file = request.files['key_image']
        
        timestamp = int(time.time())
        stego_path = os.path.join(app.config['UPLOAD_FOLDER'], f"stego_{timestamp}_{secure_filename(stego_file.filename)}")
        key_path = os.path.join(app.config['UPLOAD_FOLDER'], f"key_{timestamp}_{secure_filename(key_file.filename)}")
        
        stego_file.save(stego_path)
        key_file.save(key_path)

        # 1. Generate Key from Image (Agar photo same hai, to key bhi same banegi)
        with open(key_path, 'rb') as f:
            key_bytes = f.read()
            aes_key = generate_key_from_image(key_bytes)
            
        # 2. Extract Hidden Data
        hidden_encrypted_text = reveal_data(stego_path)
        
        if not hidden_encrypted_text:
            return jsonify({'error': 'No hidden data found or image corrupted!'}), 400
            
        # 3. Decrypt Data
        original_message = decrypt_data(aes_key, hidden_encrypted_text)
        
        if original_message:
            return jsonify({'status': 'success', 'message': original_message})
        else:
            return jsonify({'error': 'ACCESS DENIED! Wrong Key Image used.'}), 403

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)