# Uniformo

AI-based School Uniform Verification System.

## Current prototype
- Python + Streamlit interface.
- Capture an image with the device camera or upload a sample.
- Preview the selected image.
- No trained AI model is connected yet; detection results are not claimed.

## Run
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Planned next steps
1. Prepare and label school-uniform images.
2. Train and evaluate a uniform-component detection model.
3. Connect the evaluated model to the app.
4. Add teacher-reviewed records.

Student photographs and identity information must stay in restricted storage with the required school and guardian permissions. Do not commit private images, credentials, or access links to this public repository.
