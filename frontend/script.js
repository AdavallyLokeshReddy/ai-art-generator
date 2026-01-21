// Configuration
const API_BASE_URL = 'http://localhost:5000/api';
let currentGeneratedImage = null;
let modelReady = false;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupEventListeners();
    loadGallery();
    updateSliderLabels();
    checkModelStatus();
});

// Check model status
async function checkModelStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        
        modelReady = data.model_available;
        
        if (data.model_loading) {
            showModelLoadingMessage();
            // Check again in 5 seconds
            setTimeout(checkModelStatus, 5000);
        } else if (!data.model_available) {
            showDemoModeWarning();
        }
    } catch (error) {
        console.log('Backend not ready yet');
        setTimeout(checkModelStatus, 3000);
    }
}

function showModelLoadingMessage() {
    const formContainer = document.querySelector('.form-container');
    if (!document.getElementById('loadingBanner')) {
        const banner = document.createElement('div');
        banner.id = 'loadingBanner';
        banner.style.cssText = `
            background: linear-gradient(135deg, #6366f1, #8b5cf6);
            color: white;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            text-align: center;
        `;
        banner.innerHTML = `
            <strong>⏳ AI Model Loading</strong><br>
            Downloading Stable Diffusion (~4GB)...<br>
            <small>First run only - takes 5-15 minutes</small>
        `;
        formContainer.insertBefore(banner, formContainer.firstChild);
    }
}

function showDemoModeWarning() {
    const formContainer = document.querySelector('.form-container');
    if (!document.getElementById('demoBanner')) {
        const banner = document.createElement('div');
        banner.id = 'demoBanner';
        banner.style.cssText = `
            background: #f59e0b;
            color: white;
            padding: 15px;
            border-radius: 8px;
            margin-bottom: 20px;
            text-align: center;
        `;
        banner.innerHTML = `
            <strong>📷 Demo Mode</strong><br>
            Using placeholder images (real AI model not available)<br>
            <small>Install torch and diffusers for real image generation</small>
        `;
        formContainer.insertBefore(banner, formContainer.firstChild);
    }
}
    // Form submission
    document.getElementById('generatorForm').addEventListener('submit', handleGenerate);

    // Prompt character counter
    const promptInput = document.getElementById('prompt');
    promptInput.addEventListener('input', (e) => {
        const charCount = e.target.value.length;
        document.getElementById('charCount').textContent = Math.min(charCount, 500);
        e.target.value = e.target.value.substring(0, 500);
    });

    // Slider value displays
    document.getElementById('steps').addEventListener('input', (e) => {
        document.getElementById('stepsValue').textContent = e.target.value;
    });

    document.getElementById('guidance').addEventListener('input', (e) => {
        document.getElementById('guidanceValue').textContent = e.target.value;
    });

    document.getElementById('width').addEventListener('input', (e) => {
        document.getElementById('widthValue').textContent = e.target.value;
    });

    document.getElementById('height').addEventListener('input', (e) => {
        document.getElementById('heightValue').textContent = e.target.value;
    });
}

function updateSliderLabels() {
    document.getElementById('stepsValue').textContent = document.getElementById('steps').value;
    document.getElementById('guidanceValue').textContent = document.getElementById('guidance').value;
    document.getElementById('widthValue').textContent = document.getElementById('width').value;
    document.getElementById('heightValue').textContent = document.getElementById('height').value;
}

// Generate Image
async function handleGenerate(e) {
    e.preventDefault();

    const prompt = document.getElementById('prompt').value.trim();
    
    if (!prompt) {
        showError('Please enter a prompt');
        return;
    }

    const generateBtn = document.getElementById('generateBtn');
    const btnText = document.getElementById('btnText');
    const btnLoader = document.getElementById('btnLoader');

    generateBtn.disabled = true;
    btnText.textContent = 'Generating...';
    btnLoader.classList.remove('hidden');

    try {
        const response = await fetch(`${API_BASE_URL}/generate`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                prompt: prompt,
                negative_prompt: document.getElementById('negativePrompt').value,
                num_inference_steps: parseInt(document.getElementById('steps').value),
                guidance_scale: parseFloat(document.getElementById('guidance').value),
                height: parseInt(document.getElementById('height').value),
                width: parseInt(document.getElementById('width').value),
            })
        });

        if (response.status === 202) {
            // Model still loading
            const errorData = await response.json();
            throw new Error('⏳ Model is still loading. Please wait a few moments and try again.');
        }

        if (!response.ok) {
            const errorData = await response.json();
            throw new Error(errorData.error || 'Failed to generate image');
        }

        const data = await response.json();
        
        if (data.success) {
            currentGeneratedImage = {
                image: data.image,
                filename: data.filename,
                prompt: data.prompt
            };
            showResult(data.image, data.prompt);
            loadGallery();
        } else {
            throw new Error(data.error || 'Unknown error occurred');
        }
    } catch (error) {
        showError(error.message || 'Failed to generate image. Please try again.');
    } finally {
        generateBtn.disabled = false;
        btnText.textContent = 'Generate Image';
        btnLoader.classList.add('hidden');
    }
}

// Display Result
function showResult(imageData, prompt) {
    document.getElementById('generatedImage').src = imageData;
    document.getElementById('resultPrompt').textContent = prompt;
    document.getElementById('resultContainer').classList.remove('hidden');
}

// Close Result
function newGeneration() {
    document.getElementById('resultContainer').classList.add('hidden');
    document.getElementById('prompt').focus();
}

// Download Image
function downloadImage() {
    if (!currentGeneratedImage) return;

    const link = document.createElement('a');
    link.href = currentGeneratedImage.image;
    link.download = `${currentGeneratedImage.filename}.png`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
}

// Error Handling
function showError(message) {
    document.getElementById('errorMessage').textContent = message;
    document.getElementById('errorContainer').classList.remove('hidden');
}

function closeError() {
    document.getElementById('errorContainer').classList.add('hidden');
}

// Gallery
async function loadGallery() {
    try {
        const response = await fetch(`${API_BASE_URL}/images`);
        
        if (!response.ok) {
            throw new Error('Failed to load gallery');
        }

        const data = await response.json();
        const galleryContainer = document.getElementById('galleryContainer');
        const images = data.images || [];

        if (images.length === 0) {
            galleryContainer.innerHTML = '<p class="gallery-empty">No images generated yet. Create your first artwork!</p>';
            return;
        }

        galleryContainer.innerHTML = images.map(img => `
            <div class="gallery-item" onclick="viewImage('${img.filename}')">
                <img src="${img.url}" alt="Generated artwork" loading="lazy">
            </div>
        `).join('');
    } catch (error) {
        console.error('Error loading gallery:', error);
    }
}

function viewImage(filename) {
    const modal = document.getElementById('resultContainer');
    const img = document.getElementById('generatedImage');
    img.src = `${API_BASE_URL}/images/${filename}`;
    modal.classList.remove('hidden');
}

// Close modal on background click
document.addEventListener('click', (e) => {
    const resultContainer = document.getElementById('resultContainer');
    const errorContainer = document.getElementById('errorContainer');
    
    if (e.target === resultContainer) {
        resultContainer.classList.add('hidden');
    }
    if (e.target === errorContainer) {
        errorContainer.classList.add('hidden');
    }
});

// Close modal on Escape key
document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
        document.getElementById('resultContainer').classList.add('hidden');
        document.getElementById('errorContainer').classList.add('hidden');
    }
});
