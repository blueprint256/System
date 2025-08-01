import cloudinary
from huggingface_hub import InferenceClient
import os
from dotenv import load_dotenv
from openai import OpenAI
load_dotenv()


hugging_client = InferenceClient(
    provider="together",
    api_key=os.getenv("IMAGE_GEN_API_KEY"),
)

# Configuration
cloudinary.config(
    cloud_name=os.getenv("CLOUD_NAME"),
    api_key="434993821864983",
    api_secret=os.getenv("CLOUDINARY_API_SECRET"),  # Click 'View API Keys' above to copy your API secret
    secure=True
)

# end of cloudinary
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)
