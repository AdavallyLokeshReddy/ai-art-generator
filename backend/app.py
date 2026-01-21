from flask import Flask, request, jsonify, send_file, send_from_directory
from flask_cors import CORS
from PIL import Image
import io
import os
import base64
from datetime import datetime
import logging
import threading
import time

# Get the parent directory to serve frontend files
FRONTEND_PATH = os.path.join(os.path.dirname(__file__), '..', 'frontend')

app = Flask(__name__, 
            static_folder=FRONTEND_PATH,
            static_url_path='')
CORS(app)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration
UPLOAD_FOLDER = 'generated_images'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize device info
device = "cpu"
pipe_available = False
pipe = None
model_loading = False
model_loaded = False

logger.info(f"Using device: {device}")

def load_model_background():
    """Load the model in a background thread"""
    global pipe, pipe_available, device, model_loading, model_loaded
    
    try:
        model_loading = True
        logger.info("=" * 60)
        logger.info("Loading Stable Diffusion model in background...")
        logger.info("First run: downloading ~4GB of model files...")
        logger.info("This may take 5-15 minutes depending on internet speed")
        logger.info("=" * 60)
        
        import torch
        from diffusers import StableDiffusionPipeline
        
        device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"Device: {device}")
        
        pipe = StableDiffusionPipeline.from_pretrained(
            "runwayml/stable-diffusion-v1-5",
            torch_dtype=torch.float32,
            use_auth_token=False
        )
        
        pipe = pipe.to(device)
        pipe.enable_attention_slicing()
        
        pipe_available = True
        model_loaded = True
        model_loading = False
        logger.info("=" * 60)
        logger.info("✓ Stable Diffusion model loaded successfully!")
        logger.info("Ready for image generation")
        logger.info("=" * 60)
        
    except KeyboardInterrupt:
        logger.warning("Model loading was cancelled")
        model_loading = False
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        logger.warning("Falling back to demo mode")
        pipe_available = False
        model_loading = False

# Start model loading in background thread
model_thread = threading.Thread(target=load_model_background, daemon=True)
model_thread.start()
# Serve the frontend
@app.route('/')
def serve_frontend():
    """Serve the main index.html file"""
    return send_from_directory(FRONTEND_PATH, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS)"""
    return send_from_directory(FRONTEND_PATH, path)


def generate_demo_image(prompt, width=512, height=512):
    """Generate a demo placeholder image with the prompt text"""
    from PIL import ImageDraw
    import random
    
    # Create a gradient background
    img = Image.new('RGB', (width, height), color=(20, 29, 58))
    draw = ImageDraw.Draw(img)
    
    # Add some colorful rectangles to simulate generated art
    colors = [(99, 102, 241), (139, 92, 246), (236, 72, 153), (59, 130, 246)]
    for i in range(20):
        x1 = random.randint(0, width)
        y1 = random.randint(0, height)
        x2 = x1 + random.randint(50, 300)
        y2 = y1 + random.randint(50, 300)
        color = random.choice(colors)
        draw.rectangle([x1, y1, x2, y2], fill=color, outline=color)
    
    # Add prompt text
    try:
        # Add text in center
        text = f"AI Generated:\n{prompt[:40]}..."
        draw.text((width//4, height//2 - 50), text, fill=(255, 255, 255), font=None)
    except:
        pass
    
    return img

@app.route('/api/health', methods=['GET'])
def health():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'device': device,
        'model_available': pipe_available,
        'model_loading': model_loading,
        'model_loaded': model_loaded
    })

@app.route('/api/generate', methods=['POST'])
def generate_image():
    """Generate an image based on a prompt"""
    try:
        data = request.get_json()
        
        if not data or 'prompt' not in data:
            return jsonify({'error': 'Missing prompt'}), 400
        
        prompt = data.get('prompt', '')
        negative_prompt = data.get('negative_prompt', '')
        num_inference_steps = int(data.get('num_inference_steps', 50))
        guidance_scale = float(data.get('guidance_scale', 7.5))
        height = int(data.get('height', 512))
        width = int(data.get('width', 512))
        
        if not prompt:
            return jsonify({'error': 'Prompt cannot be empty'}), 400
        
        # Check if model is available
        if model_loading:
            return jsonify({'error': 'Model is still loading. Please wait...', 'loading': True}), 202
        
        if not pipe_available:
            logger.warning("Using demo mode - generating placeholder image")
            image = generate_demo_image(prompt, width, height)
        else:
            logger.info(f"Generating image with prompt: {prompt}")
            import torch
            with torch.no_grad():
                result = pipe(
                    prompt=prompt,
                    negative_prompt=negative_prompt if negative_prompt else None,
                    num_inference_steps=num_inference_steps,
                    guidance_scale=guidance_scale,
                    height=height,
                    width=width
                )
                image = result.images[0]
        
        # Save the image
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"generated_{timestamp}.png"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        image.save(filepath)
        
        # Convert to base64 for sending to frontend
        img_io = io.BytesIO()
        image.save(img_io, 'PNG')
        img_io.seek(0)
        img_base64 = base64.b64encode(img_io.getvalue()).decode()
        
        logger.info(f"Image generated successfully: {filename}")
        
        return jsonify({
            'success': True,
            'image': f"data:image/png;base64,{img_base64}",
            'filename': filename,
            'prompt': prompt,
            'model': 'Stable Diffusion v1.5' if pipe_available else 'Demo Mode'
        })
    
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/variations', methods=['GET'])
def get_model_variations():
    """Get available model variations"""
    variations = {
        'models': [
            {'id': 'sd-v1-5', 'name': 'Stable Diffusion v1.5', 'description': 'Standard model'},
            {'id': 'sd-v2', 'name': 'Stable Diffusion v2', 'description': 'Improved model'}
        ],
        'steps': {
            'min': 20,
            'max': 100,
            'default': 50
        },
        'guidance': {
            'min': 1.0,
            'max': 20.0,
            'default': 7.5
        }
    }
    return jsonify(variations)

@app.route('/api/images/<filename>', methods=['GET'])
def get_image(filename):
    """Retrieve a generated image"""
    try:
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        if not os.path.exists(filepath):
            return jsonify({'error': 'Image not found'}), 404
        return send_file(filepath, mimetype='image/png')
    except Exception as e:
        logger.error(f"Error retrieving image: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/images', methods=['GET'])
def list_images():
    """List all generated images"""
    try:
        images = []
        if os.path.exists(UPLOAD_FOLDER):
            for filename in sorted(os.listdir(UPLOAD_FOLDER), reverse=True):
                if filename.endswith('.png'):
                    images.append({
                        'filename': filename,
                        'url': f'/api/images/{filename}'
                    })
        return jsonify({'images': images})
    except Exception as e:
        logger.error(f"Error listing images: {e}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
