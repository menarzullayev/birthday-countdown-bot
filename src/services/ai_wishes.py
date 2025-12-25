import logging
import google.generativeai as genai
from src.config import config

class AIWishService:
    def __init__(self):
        self.enabled = config.ENABLE_AI_WISHES
        self.api_key = config.GEMINI_API_KEY
        
        if self.enabled and self.api_key:
            try:
                genai.configure(api_key=self.api_key)
                self.model = genai.GenerativeModel('gemini-pro')
                logging.info("AI Wish Service initialized with Gemini Pro.")
            except Exception as e:
                logging.error(f"Failed to initialize AI Service: {e}")
                self.enabled = False
        else:
            logging.info("AI Wish Service disabled or missing API KEY.")
            self.enabled = False

    async def generate_wish(self, name: str, lang: str = "en") -> str:
        """
        Generates a personalized birthday wish using AI.
        Returns None if disabled or error, prompting fallback.
        """
        if not self.enabled:
            return None

        # Simple prompt construction based on language
        prompts = {
            "en": f"Write a short, warm, and emoji-filled birthday wish for {name}.",
            "ru": f"Напиши короткое, теплое поздравление с днем рождения для {name} с эмодзи.",
            "uz": f"{name} uchun qisqa, samimiy va emojilarga boy tug'ilgan kun tabrigi yozing.",
            "uz_cyrl": f"{name} учун қисқа, самимий ва эмоджиларга бой туғилган кун табриги ёзинг."
        }
        
        prompt = prompts.get(lang, prompts["en"])

        try:
            # Run in executor if synchronous, but google-generativeai 'generate_content' is sync by default?
            # Actually newer versions support async, but let's assume sync for safety or use `generate_content_async`.
            # Checking docs: `await model.generate_content_async(prompt)` exists.
            
            response = await self.model.generate_content_async(prompt)
            return response.text
        except Exception as e:
            logging.error(f"AI generation error: {e}")
            return None

ai_service = AIWishService()
