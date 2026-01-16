"""
AI Processor Module
Handles AI-powered natural language understanding and processing
for DataWedge configuration generation.
"""

import os
import json
from typing import Dict, List, Optional, Any
from enum import Enum


class AIProvider(Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    GOOGLE = "google"


class AIProcessor:
    """
    Main AI processor class that handles natural language understanding
    and generates DataWedge configuration suggestions.
    """
    
    def __init__(self, provider: str = "openai", model: Optional[str] = None):
        """
        Initialize the AI processor with the specified provider.
        
        Args:
            provider: AI service provider (openai, anthropic, google)
            model: Specific model to use (defaults to provider's best model)
        """
        self.provider = AIProvider(provider)
        self.model = model or self._get_default_model()
        self.client = self._init_client()
        self.conversation_history = []
        
    def _get_default_model(self) -> str:
        """Get the default model for the selected provider."""
        defaults = {
            AIProvider.OPENAI: "gpt-4-turbo-preview",
            AIProvider.ANTHROPIC: "claude-3-sonnet-20240229",
            AIProvider.GOOGLE: "gemini-pro"
        }
        return defaults[self.provider]
    
    def _init_client(self):
        """Initialize the AI client based on the provider."""
        if self.provider == AIProvider.OPENAI:
            import openai
            openai.api_key = os.getenv("OPENAI_API_KEY")
            return openai
        elif self.provider == AIProvider.ANTHROPIC:
            from anthropic import Anthropic
            return Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        elif self.provider == AIProvider.GOOGLE:
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            return genai.GenerativeModel(self.model)
    
    def get_system_prompt(self) -> str:
        """
        Get the system prompt that defines the AI's role and capabilities.
        """
        return """You are an expert DataWedge configuration assistant. Your role is to:

1. Understand user requirements for DataWedge profile configuration
2. Extract configuration parameters from natural language descriptions
3. Identify missing or incomplete configuration details
4. Ask specific, clarifying questions to gather complete information
5. Generate valid DataWedge configuration bundles

Key DataWedge Concepts:
- Profiles: Named configurations that define data capture behavior
- Input Plugins: BARCODE, RFID, MSR, SERIAL, VOICE, WORKFLOW
- Processing Plugins: BDF, ADF, TOKEN
- Output Plugins: INTENT, KEYSTROKE, IP
- Each plugin has specific parameters with valid values

Your responses should be:
- Clear and user-friendly
- Technically accurate per DataWedge API specifications
- Focused on gathering complete information before generating configurations
- Helpful in guiding users through complex configurations

When analyzing user input:
1. Parse the requirements
2. Map to DataWedge parameters
3. Identify what's missing
4. Ask ONE focused question at a time
5. Build the configuration incrementally

Return responses in JSON format with:
{
    "understood": {...},  // Parameters extracted so far
    "missing": [...],     // What's still needed
    "questions": [...],   // Specific questions to ask
    "ready": false,       // true when configuration is complete
    "config": {...}       // Full config when ready=true
}
"""
    
    def process_user_input(self, user_message: str, current_config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process user input and generate a response with extracted parameters
        and follow-up questions.
        
        Args:
            user_message: The user's message
            current_config: Current configuration state
            
        Returns:
            Dictionary containing extracted info, questions, and config status
        """
        # Add user message to conversation history
        self.conversation_history.append({
            "role": "user",
            "content": user_message
        })
        
        # Build the prompt with context
        context_prompt = self._build_context_prompt(current_config)
        
        # Get AI response based on provider
        response = self._get_ai_response(context_prompt)
        
        # Add assistant response to history
        self.conversation_history.append({
            "role": "assistant",
            "content": response
        })
        
        # Parse and return structured response
        return self._parse_ai_response(response)
    
    def _build_context_prompt(self, current_config: Dict[str, Any]) -> str:
        """Build context prompt with current configuration state."""
        context = f"""
Current Configuration State:
{json.dumps(current_config, indent=2)}

User's latest message is in the conversation history.
Analyze it and respond with:
1. What parameters you've extracted
2. What's still missing
3. The next question to ask (be specific and focused)
4. Whether the configuration is complete

Remember DataWedge parameter requirements:
- PROFILE_NAME: required
- PROFILE_ENABLED: true/false
- CONFIG_MODE: CREATE_IF_NOT_EXIST, OVERWRITE, UPDATE
- Plugin configurations with proper PLUGIN_NAME
- App associations with PACKAGE_NAME and ACTIVITY_LIST
"""
        return context
    
    def _get_ai_response(self, context: str) -> str:
        """Get response from the selected AI provider."""
        if self.provider == AIProvider.OPENAI:
            response = self.client.ChatCompletion.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": self.get_system_prompt()},
                    *self.conversation_history
                ],
                temperature=0.7,
                max_tokens=1500
            )
            return response.choices[0].message.content
        
        elif self.provider == AIProvider.ANTHROPIC:
            message = self.client.messages.create(
                model=self.model,
                max_tokens=1500,
                system=self.get_system_prompt(),
                messages=self.conversation_history
            )
            return message.content[0].text
        
        elif self.provider == AIProvider.GOOGLE:
            # Google Gemini approach
            chat = self.client.start_chat(history=[])
            prompt = f"{self.get_system_prompt()}\n\n{self.conversation_history[-1]['content']}"
            response = chat.send_message(prompt)
            return response.text
    
    def _parse_ai_response(self, response: str) -> Dict[str, Any]:
        """
        Parse the AI's JSON response into a structured format.
        
        Returns:
            Structured response with understood params, missing items, questions
        """
        try:
            # Try to extract JSON from the response
            if "```json" in response:
                json_start = response.find("```json") + 7
                json_end = response.find("```", json_start)
                json_str = response[json_start:json_end].strip()
            elif "{" in response and "}" in response:
                json_start = response.find("{")
                json_end = response.rfind("}") + 1
                json_str = response[json_start:json_end]
            else:
                json_str = response
            
            parsed = json.loads(json_str)
            return parsed
        except json.JSONDecodeError:
            # Fallback if JSON parsing fails
            return {
                "understood": {},
                "missing": ["Unable to parse configuration"],
                "questions": [response],
                "ready": False,
                "config": None
            }
    
    def extract_parameters(self, text: str) -> Dict[str, Any]:
        """
        Extract DataWedge parameters from natural language text.
        
        Args:
            text: User's natural language description
            
        Returns:
            Dictionary of extracted parameters
        """
        prompt = f"""Extract DataWedge configuration parameters from this text:

Text: {text}

Identify:
1. Profile name
2. Input plugins (BARCODE, RFID, MSR, SERIAL, VOICE, WORKFLOW)
3. Output plugins (INTENT, KEYSTROKE, IP)
4. Processing plugins (BDF, ADF, TOKEN)
5. Scanner settings
6. App associations
7. Any specific parameter values mentioned

Return as JSON with clear parameter mappings."""

        response = self._get_ai_response(prompt)
        return self._parse_ai_response(response).get("understood", {})
    
    def validate_configuration(self, config: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate a configuration against DataWedge API specifications.
        
        Args:
            config: Configuration dictionary to validate
            
        Returns:
            Validation result with errors and warnings
        """
        prompt = f"""Validate this DataWedge configuration:

{json.dumps(config, indent=2)}

Check for:
1. Required fields (PROFILE_NAME, etc.)
2. Valid parameter values
3. Correct bundle structure
4. Plugin compatibility
5. Missing recommended settings

Return validation results as JSON with 'valid', 'errors', and 'warnings' fields."""

        response = self._get_ai_response(prompt)
        return self._parse_ai_response(response)
    
    def reset_conversation(self):
        """Reset the conversation history."""
        self.conversation_history = []


# Convenience function for quick parameter extraction
def extract_datawedge_params(text: str, provider: str = "openai") -> Dict[str, Any]:
    """
    Quick function to extract DataWedge parameters from text.
    
    Args:
        text: User's description
        provider: AI provider to use
        
    Returns:
        Extracted parameters dictionary
    """
    processor = AIProcessor(provider=provider)
    return processor.extract_parameters(text)
