"""
Model Factory for AI Integration
Supports Google Gemini and Anthropic Claude for transcript analysis
"""

import os
from typing import Optional
import google.generativeai as genai
from anthropic import Anthropic


class GeminiModel:
    """Google Gemini model wrapper with compatible interface"""

    def __init__(self, api_key: str, model_name: str = "gemini-2.5-flash"):
        """
        Initialize Gemini model

        Args:
            api_key: Google API key for Gemini
            model_name: Gemini model name (default: gemini-1.5-flash)
        """
        if not api_key:
            raise ValueError("Google Gemini API key is required")

        genai.configure(api_key=api_key)
        self.model_name = model_name
        self.model = genai.GenerativeModel(model_name)

    def generate_response(
        self,
        system_prompt: str,
        user_content: str,
        temperature: float = 0.7
    ) -> str:
        """
        Generate response using Gemini API

        Args:
            system_prompt: System instruction for the model
            user_content: User's content/prompt
            temperature: Sampling temperature (0.0 to 1.0)

        Returns:
            Generated text response
        """
        try:
            # Combine system prompt and user content
            full_prompt = f"{system_prompt}\n\n{user_content}"

            # Configure generation settings
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=500,  # Match typical intro length
            )

            # Configure safety settings to allow more content
            safety_settings = [
                {
                    "category": "HARM_CATEGORY_HARASSMENT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_HATE_SPEECH",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                    "threshold": "BLOCK_NONE"
                },
                {
                    "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                    "threshold": "BLOCK_NONE"
                }
            ]

            # Generate response
            response = self.model.generate_content(
                full_prompt,
                generation_config=generation_config,
                safety_settings=safety_settings
            )

            # Check if response was blocked by safety filters BEFORE accessing .text
            try:
                if not response.candidates or not response.candidates[0].content.parts:
                    # Safety filter blocked - return a generic intro
                    print("⚠️ Content blocked by safety filters, using generic intro")
                    return "Check out this exciting moment from the video! You won't want to miss what happens next."
            except (AttributeError, IndexError):
                # Malformed response - use fallback
                print("⚠️ Malformed response, using generic intro")
                return "Check out this exciting moment from the video! You won't want to miss what happens next."

            # Extract text from response
            try:
                if response.text:
                    return response.text.strip()
                else:
                    # Empty response
                    return "Check out this exciting clip! Watch to see what happens."
            except ValueError as e:
                # response.text throws ValueError when blocked by safety filters
                if "finish_reason" in str(e):
                    print(f"⚠️ Content filtered by safety filters, using generic intro")
                    return "Watch this interesting moment from the video!"
                else:
                    # Other ValueError
                    print(f"⚠️ Error accessing response text: {str(e)}")
                    return "Check out this amazing clip!"

        except Exception as e:
            # Log error but return generic intro instead of raising
            print(f"⚠️ Gemini API error: {str(e)}")
            return "Watch this exciting clip from the video!"


class ClaudeModel:
    """Anthropic Claude model wrapper with compatible interface"""

    def __init__(self, api_key: str, model_name: str = "claude-3-5-haiku-20241022"):
        """
        Initialize Claude model

        Args:
            api_key: Anthropic API key
            model_name: Claude model name (default: claude-3-5-haiku-20241022)
        """
        if not api_key:
            raise ValueError("Anthropic API key is required")

        self.client = Anthropic(api_key=api_key)
        self.model_name = model_name

    def generate_response(
        self,
        system_prompt: str,
        user_content: str,
        temperature: float = 0.7
    ) -> str:
        """
        Generate response using Claude API

        Args:
            system_prompt: System instruction for the model
            user_content: User's content/prompt
            temperature: Sampling temperature (0.0 to 1.0)

        Returns:
            Generated text response
        """
        try:
            response = self.client.messages.create(
                model=self.model_name,
                max_tokens=2000,  # Збільшено з 500 до 2000 для повних JSON відповідей
                temperature=temperature,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_content}
                ]
            )

            # Extract text from response
            if response.content and len(response.content) > 0:
                return response.content[0].text.strip()
            else:
                return "Check out this amazing clip!"

        except Exception as e:
            print(f"⚠️ Claude API error: {str(e)}")
            return "Watch this exciting clip from the video!"


def get_model(model_type: str, model_name: str):
    """
    Factory function to get AI model instance

    Args:
        model_type: Type of model ("gemini" or "claude")
        model_name: Specific model name

    Returns:
        Model instance

    Raises:
        ValueError: If model type is not supported or API key is missing
    """
    if model_type.lower() == "gemini":
        api_key = os.getenv("GOOGLE_GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GOOGLE_GEMINI_API_KEY environment variable is required. "
                "Get your API key from: https://makersuite.google.com/app/apikey"
            )
        return GeminiModel(api_key=api_key, model_name=model_name)
    elif model_type.lower() == "claude":
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY environment variable is required. "
                "Get your API key from: https://console.anthropic.com/"
            )
        return ClaudeModel(api_key=api_key, model_name=model_name)
    else:
        raise ValueError(
            f"Unsupported model type: {model_type}. "
            f"Supported types: gemini, claude"
        )
