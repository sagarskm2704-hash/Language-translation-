from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
from googletrans import Translator
import logging
from gtts import gTTS
import io

app = Flask(__name__)
CORS(app)  # ✅ Enable CORS for all routes
translator = Translator()

# Configure logging
logging.basicConfig(level=logging.INFO)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)  # Only show actual errors

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/translate', methods=['POST'])
def translate():
    """Translation endpoint"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        source_lang = data.get('source_lang')
        target_lang = data.get('target_lang')

        logging.info(f"Translation request - Text: '{text[:50]}...', Source: {source_lang}, Target: {target_lang}")

        if not text:
            return jsonify({'error': 'No text provided'}), 400

        if not target_lang:
            return jsonify({'error': 'No target language specified'}), 400

        # ✅ Perform translation
        result = translator.translate(
            text,
            src=source_lang if source_lang else 'auto',
            dest=target_lang
        )

        return jsonify({
            'translated_text': result.text,
            'source_lang': result.src,
            'target_lang': target_lang
        })

    except Exception as e:
        logging.error(f"Translation error: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/speak', methods=['POST'])
def speak():
    """Text-to-Speech endpoint for Indic and other languages"""
    try:
        data = request.get_json()
        text = data.get('text', '').strip()
        lang = data.get('lang', 'en')

        logging.info(f"TTS request - Lang: {lang}, Text: '{text[:50]}...'")

        if not text:
            return jsonify({'error': 'No text provided'}), 400

        # ✅ Generate speech using gTTS
        tts = gTTS(text=text, lang=lang, slow=False)
        
        # Save to BytesIO object (in-memory)
        audio_bytes = io.BytesIO()
        tts.write_to_fp(audio_bytes)
        audio_bytes.seek(0)

        # ✅ Return audio file
        return send_file(
            audio_bytes,
            mimetype='audio/mp3',
            as_attachment=False,
            download_name=f'speech_{lang}.mp3'
        )

    except Exception as e:
        logging.error(f"TTS error: {str(e)}")
        return jsonify({'error': str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
