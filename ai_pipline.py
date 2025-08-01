from utils import client,hugging_client,cloudinary
import cloudinary.uploader
from models import Project,db
import io

def generate_prompt(details):
    try:
        completion = client.chat.completions.create(
            model="gpt-4o",
            messages=[{
                'role': 'user',
                'content': f'Create for me a social media campaign list of slogans for this: \'{details}\'. No emojis.'
            }]
        )
        return completion.choices[0].message.content
    except Exception as e:
        raise RuntimeError(f"Prompt generation failed: {e}")

def generate_image(prompt):
    try:
        image = hugging_client.text_to_image(
            f"Generate a poster visual for this concept: {prompt}, no text, just imagery.",
            model="black-forest-labs/FLUX.1-dev",
        )
        return image
    except Exception as e:
        raise RuntimeError(f"Image generation failed: {e}")

def upload_image_to_cloudinary(image, public_id):
    try:
        buffer = io.BytesIO()
        image.save(buffer, format="PNG")
        buffer.seek(0)

        upload_result = cloudinary.uploader.upload(
            buffer,
            folder="ai_images",
            public_id=public_id,
            overwrite=True,
            resource_type="image"
        )
        return upload_result["secure_url"]
    except Exception as e:
        raise RuntimeError(f"Image upload failed: {e}")

def save_project(campaign_name, details, prompt, image_url):
    try:
        project = Project(
            campaign_name=campaign_name,
            details=details,
            generated_slogan=prompt,
            image_url=image_url
        )
        db.session.add(project)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        raise RuntimeError(f"Database save failed: {e}")
