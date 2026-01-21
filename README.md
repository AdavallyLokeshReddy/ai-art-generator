# AI Art Generator

A modern web application for generating AI artwork using Stable Diffusion and Flask backend.

## Features

- 🎨 **AI-Powered Image Generation**: Create stunning artwork from text prompts using Stable Diffusion
- ⚙️ **Customizable Parameters**: Control inference steps, guidance scale, and image dimensions
- 🖼️ **Image Gallery**: View and manage all generated images
- 🎯 **Negative Prompts**: Specify what you don't want in the image
- 📱 **Responsive Design**: Works seamlessly on desktop and mobile devices
- ⚡ **Real-time Generation**: Fast image generation with GPU acceleration

## System Requirements

- Python 3.8 or higher
- 8GB RAM minimum (16GB+ recommended)
- GPU with CUDA support (optional but highly recommended for faster generation)
- 8GB free disk space for model

## Installation

1. **Clone or download the project**
```bash
cd AI-ART-GENERATOR
```

2. **Create a virtual environment (recommended)**
```bash
python -m venv venv

# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

3. **Install dependencies**
```bash
python generate.py
```

Or manually:
```bash
pip install -r requirements.txt
```

## Usage

### Running the Application

1. **Start the backend server**
```bash
python backend/app.py
```
The server will start on `http://localhost:5000`

2. **Open the frontend**
- Open `frontend/index.html` in your web browser
- Or use a local web server:
```bash
# Python 3
python -m http.server 8000 --directory frontend

# Then visit: http://localhost:8000
```

### Using the Generator

1. **Enter a prompt**: Describe the image you want to create
2. **Optional negative prompt**: Specify what to avoid
3. **Adjust settings**:
   - Steps: More steps = better quality but slower (20-100)
   - Guidance Scale: How strongly to follow the prompt (1-20)
   - Width/Height: Image dimensions (256-768px)
4. **Click "Generate Image"**: Wait for the AI to create your artwork
5. **Download or continue**: Save your image or generate another

## API Endpoints

### Health Check
- `GET /api/health` - Check server status

### Image Generation
- `POST /api/generate` - Generate a new image
```json
{
  "prompt": "A beautiful sunset over mountains",
  "negative_prompt": "blurry, low quality",
  "num_inference_steps": 50,
  "guidance_scale": 7.5,
  "height": 512,
  "width": 512
}
```

### Gallery
- `GET /api/images` - List all generated images
- `GET /api/images/<filename>` - Retrieve a specific image

### Model Information
- `GET /api/variations` - Get available models and parameter ranges

## Project Structure

```
AI ART GENERATOR/
├── generate.py          # Main entry point and setup script
├── requirements.txt     # Python dependencies
├── backend/
│   └── app.py          # Flask backend server
├── frontend/
│   ├── index.html      # Main HTML interface
│   ├── styles.css      # Styling
│   └── script.js       # Frontend logic
└── generated_images/   # Folder for saved images (auto-created)
```

## Advanced Configuration

### GPU Acceleration
The system automatically detects and uses CUDA if available. To force CPU mode:
```python
# In backend/app.py, modify the device line:
device = "cpu"
```

### Model Selection
Change the model in `backend/app.py`:
```python
# Current: Stable Diffusion v1.5
pipe = StableDiffusionPipeline.from_pretrained("runwayml/stable-diffusion-v1-5")

# Alternative: Stable Diffusion v2
# pipe = StableDiffusionPipeline.from_pretrained("stabilityai/stable-diffusion-2")
```

### Custom Settings
Edit these in `backend/app.py`:
- `UPLOAD_FOLDER`: Directory for generated images
- Model download cache location

## Troubleshooting

### "Model not loaded" error
- The first run downloads the model (~5GB), which takes time
- Ensure you have 8GB+ free disk space
- Check internet connection

### Out of Memory (OOM) error
- Reduce image dimensions (try 512x512 or lower)
- Reduce inference steps (try 30-40)
- Use CPU mode instead of GPU if needed
- Close other applications

### Slow generation
- Use a GPU for acceleration (NVIDIA CUDA recommended)
- Reduce steps (faster but lower quality)
- Reduce image dimensions

### CORS errors
- Ensure Flask backend is running on port 5000
- Frontend automatically connects to `http://localhost:5000`

## Performance Tips

1. **GPU is essential**: Generation is ~10x faster with NVIDIA GPU
2. **Steps vs Quality**: Start with 30-40 steps, increase if needed
3. **Prompt engineering**: More detailed prompts = better results
4. **Batch generation**: Generate multiple images to refine prompts

## Dependencies

- **Flask**: Web framework for backend
- **Transformers**: Hugging Face model library
- **Diffusers**: Stable Diffusion implementation
- **PyTorch**: Deep learning framework
- **Pillow**: Image processing
- **CORS**: Cross-origin resource sharing support

## License

This project uses open-source libraries. Stable Diffusion model is available under the Hugging Face license.

## Credits

- Stable Diffusion: Stability AI
- Hugging Face: Transformers and Diffusers libraries
- OpenAI: CLIP model used by Stable Diffusion

## Support

For issues or questions:
1. Check the Troubleshooting section
2. Review error messages in the browser console
3. Check Flask server logs for backend errors

## Future Enhancements

- [ ] Model selection UI
- [ ] Image editing/inpainting
- [ ] Batch generation
- [ ] User authentication
- [ ] Image sharing
- [ ] Advanced prompt templates
- [ ] Image upscaling
- [ ] ControlNet integration

## Disclaimer

This tool generates images using AI. Users are responsible for ensuring generated images comply with local laws and ethical guidelines. Do not use for creating misleading or harmful content.

---

**Enjoy creating amazing AI artwork!** 🎨✨
