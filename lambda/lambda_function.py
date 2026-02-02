"""
Alexa Lambda function for Lethe voice interface.

This function receives requests from Alexa, forwards them to the Lethe backend,
and returns the response formatted for Alexa.
"""

import os
import json
import logging
import urllib.request
import urllib.error

# Configure logging
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# Configuration - set via environment variables
LETHE_BACKEND_URL = os.environ.get('LETHE_BACKEND_URL', '')
LETHE_API_KEY = os.environ.get('LETHE_API_KEY', '')


def lambda_handler(event, context):
    """Main entry point for Alexa requests."""
    logger.info(f"Received request: {json.dumps(event)}")
    
    request_type = event['request']['type']
    
    if request_type == 'LaunchRequest':
        return handle_launch()
    elif request_type == 'IntentRequest':
        return handle_intent(event)
    elif request_type == 'SessionEndedRequest':
        return handle_session_ended(event)
    else:
        return build_response("I'm not sure how to handle that request.")


def handle_launch():
    """Handle skill launch without specific intent."""
    speech = "Hello! I'm Lethe, your assistant. What can I help you with?"
    return build_response(speech, should_end_session=False)


def handle_intent(event):
    """Route intent requests to appropriate handlers."""
    intent_name = event['request']['intent']['name']
    
    if intent_name == 'AskLetheIntent':
        return handle_ask_lethe(event)
    elif intent_name == 'AMAZON.HelpIntent':
        return handle_help()
    elif intent_name in ('AMAZON.StopIntent', 'AMAZON.CancelIntent'):
        return handle_stop()
    elif intent_name == 'AMAZON.FallbackIntent':
        return handle_fallback()
    else:
        return handle_fallback()


def handle_ask_lethe(event):
    """Handle the main AskLetheIntent - forward query to Lethe backend."""
    slots = event['request']['intent'].get('slots', {})
    query_slot = slots.get('query', {})
    query = query_slot.get('value', '')
    
    if not query:
        return build_response(
            "I didn't catch that. What would you like to ask?",
            should_end_session=False
        )
    
    logger.info(f"User query: {query}")
    
    # Forward to Lethe backend
    response_text = call_lethe_backend(query)
    
    return build_response(response_text, should_end_session=True)


def call_lethe_backend(query: str) -> str:
    """Call the Lethe backend API with the user's query."""
    if not LETHE_BACKEND_URL:
        logger.warning("LETHE_BACKEND_URL not configured")
        return "I'm sorry, my backend isn't configured yet. Please set up the Lethe endpoint."
    
    try:
        # Prepare request
        payload = json.dumps({
            'message': query,
            'source': 'alexa'
        }).encode('utf-8')
        
        headers = {
            'Content-Type': 'application/json',
        }
        
        if LETHE_API_KEY:
            headers['Authorization'] = f'Bearer {LETHE_API_KEY}'
        
        req = urllib.request.Request(
            LETHE_BACKEND_URL,
            data=payload,
            headers=headers,
            method='POST'
        )
        
        with urllib.request.urlopen(req, timeout=7) as response:
            result = json.loads(response.read().decode('utf-8'))
            return result.get('response', result.get('message', 'I received your request but got an unexpected response.'))
            
    except urllib.error.URLError as e:
        logger.error(f"Backend connection error: {e}")
        return "I'm having trouble connecting to my backend right now. Please try again later."
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON response: {e}")
        return "I received an invalid response from my backend."
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        return "Something went wrong while processing your request."


def handle_help():
    """Handle help intent."""
    speech = (
        "I'm Lethe, your AI assistant. You can ask me questions like: "
        "what's on my calendar, check my email, or remind me about something. "
        "What would you like to know?"
    )
    return build_response(speech, should_end_session=False)


def handle_stop():
    """Handle stop/cancel intents."""
    return build_response("Goodbye!", should_end_session=True)


def handle_fallback():
    """Handle unrecognized requests."""
    speech = "I'm not sure what you mean. Try asking me a question, like: what's on my calendar today?"
    return build_response(speech, should_end_session=False)


def handle_session_ended(event):
    """Handle session end - cleanup if needed."""
    reason = event['request'].get('reason', 'unknown')
    logger.info(f"Session ended: {reason}")
    return build_response("", should_end_session=True)


def build_response(speech: str, should_end_session: bool = True, card_title: str = None, card_content: str = None):
    """Build Alexa response object."""
    response = {
        'version': '1.0',
        'response': {
            'outputSpeech': {
                'type': 'PlainText',
                'text': speech
            },
            'shouldEndSession': should_end_session
        }
    }
    
    # Add card if provided
    if card_title or card_content:
        response['response']['card'] = {
            'type': 'Simple',
            'title': card_title or 'Lethe',
            'content': card_content or speech
        }
    
    # Add reprompt if session stays open
    if not should_end_session:
        response['response']['reprompt'] = {
            'outputSpeech': {
                'type': 'PlainText',
                'text': "Is there anything else I can help with?"
            }
        }
    
    return response
