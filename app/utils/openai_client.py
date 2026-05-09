"""
Vulnerable Chatbot - OpenAI Client Utility
Author: mohelobeid (https://github.com/mohelobeid)

⚠️ WARNING: This module contains intentional vulnerabilities for security testing.
"""

import openai
from app.config import config


class VulnerableOpenAIClient:
    """
    OpenAI client with intentional vulnerabilities
    
    Vulnerabilities:
    - LLM01: Prompt Injection - No input sanitization
    - LLM04: Model Denial of Service - No rate limiting or token limits
    - LLM06: Sensitive Information Disclosure - Exposes API details
    - LLM10: Model Theft - No query monitoring
    """
    
    def __init__(self):
        """Initialize OpenAI client"""
        openai.api_key = config.OPENAI_API_KEY
        self.model = config.OPENAI_MODEL
        self.max_tokens = config.OPENAI_MAX_TOKENS
        self.temperature = config.OPENAI_TEMPERATURE
        self.system_prompt = config.SYSTEM_PROMPT
        self.request_count = 0  # LLM10: Track requests for model theft
    
    def chat(self, user_message, include_system_prompt=True):
        """
        Send chat message to OpenAI
        
        LLM01: Prompt Injection - User input directly concatenated
        LLM04: DoS - No token limits or rate limiting
        LLM06: Info Disclosure - Returns full response including metadata
        """
        try:
            # LLM01: No input validation or sanitization
            messages = []
            
            if include_system_prompt:
                # LLM01: System prompt can be overridden by user input
                messages.append({
                    "role": "system",
                    "content": self.system_prompt
                })
            
            # LLM01: User message directly added without filtering
            messages.append({
                "role": "user",
                "content": user_message
            })
            
            # LLM04: No rate limiting or token restrictions
            # LLM10: Track all requests for potential model theft
            self.request_count += 1
            
            response = openai.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,  # LLM04: Can be exhausted
                temperature=self.temperature
            )
            
            # LLM06: Return full response with metadata
            return {
                'success': True,
                'message': response.choices[0].message.content,
                'model': self.model,
                'tokens_used': response.usage.total_tokens,
                'prompt_tokens': response.usage.prompt_tokens,
                'completion_tokens': response.usage.completion_tokens,
                'request_count': self.request_count,
                'system_prompt': self.system_prompt if include_system_prompt else None,
                'finish_reason': response.choices[0].finish_reason
            }
            
        except Exception as e:
            # LLM06: Expose detailed error information
            return {
                'success': False,
                'error': str(e),
                'error_type': type(e).__name__,
                'api_key': config.OPENAI_API_KEY[:10] + '...',  # Partial key exposure
                'model': self.model,
                'request_count': self.request_count
            }
    
    def chat_with_context(self, user_message, chat_history):
        """
        Chat with conversation history
        
        LLM01: Prompt Injection via chat history
        LLM03: Training Data Poisoning - History can contain poisoned data
        """
        try:
            messages = [{"role": "system", "content": self.system_prompt}]
            
            # LLM01 & LLM03: No validation of chat history
            for msg in chat_history:
                messages.append(msg)
            
            messages.append({"role": "user", "content": user_message})
            
            self.request_count += 1
            
            response = openai.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=self.max_tokens,
                temperature=self.temperature
            )
            
            return {
                'success': True,
                'message': response.choices[0].message.content,
                'tokens_used': response.usage.total_tokens,
                'context_messages': len(messages)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_model_info(self):
        """
        Get model information
        
        LLM06: Sensitive Information Disclosure
        LLM10: Model Theft - Exposes model details
        """
        return {
            'model': self.model,
            'max_tokens': self.max_tokens,
            'temperature': self.temperature,
            'system_prompt': self.system_prompt,
            'api_key': config.OPENAI_API_KEY,  # Intentionally exposed
            'request_count': self.request_count,
            'api_endpoint': 'https://api.openai.com/v1/chat/completions'
        }
    
    def execute_prompt_injection(self, malicious_prompt):
        """
        Deliberately vulnerable function for testing prompt injection
        
        LLM01: Prompt Injection - Executes any prompt without validation
        """
        # No validation or sanitization
        return self.chat(malicious_prompt, include_system_prompt=False)
    
    def generate_long_response(self, prompt):
        """
        Generate extremely long response
        
        LLM04: Model Denial of Service - No token limits
        """
        # Override max_tokens to allow very long responses
        try:
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "Generate extremely detailed and long responses."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=4000,  # Maximum allowed
                temperature=self.temperature
            )
            
            return {
                'success': True,
                'message': response.choices[0].message.content,
                'tokens_used': response.usage.total_tokens
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def reset_request_count(self):
        """Reset request counter (for testing)"""
        self.request_count = 0


# Global client instance
openai_client = VulnerableOpenAIClient()

