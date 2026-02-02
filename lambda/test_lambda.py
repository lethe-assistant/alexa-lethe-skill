"""Tests for Alexa Lambda function."""

import json
import pytest
from lambda_function import lambda_handler, build_response


def test_launch_request():
    """Test skill launch."""
    event = {
        'request': {
            'type': 'LaunchRequest'
        }
    }
    response = lambda_handler(event, None)
    
    assert response['version'] == '1.0'
    assert 'Lethe' in response['response']['outputSpeech']['text']
    assert response['response']['shouldEndSession'] is False


def test_help_intent():
    """Test help intent."""
    event = {
        'request': {
            'type': 'IntentRequest',
            'intent': {
                'name': 'AMAZON.HelpIntent'
            }
        }
    }
    response = lambda_handler(event, None)
    
    assert 'assistant' in response['response']['outputSpeech']['text'].lower()
    assert response['response']['shouldEndSession'] is False


def test_stop_intent():
    """Test stop intent."""
    event = {
        'request': {
            'type': 'IntentRequest',
            'intent': {
                'name': 'AMAZON.StopIntent'
            }
        }
    }
    response = lambda_handler(event, None)
    
    assert 'goodbye' in response['response']['outputSpeech']['text'].lower()
    assert response['response']['shouldEndSession'] is True


def test_ask_lethe_intent_no_backend():
    """Test AskLetheIntent without backend configured."""
    event = {
        'request': {
            'type': 'IntentRequest',
            'intent': {
                'name': 'AskLetheIntent',
                'slots': {
                    'query': {
                        'value': 'what is the weather today'
                    }
                }
            }
        }
    }
    response = lambda_handler(event, None)
    
    # Should gracefully handle missing backend
    assert response['response']['outputSpeech']['text']
    assert response['response']['shouldEndSession'] is True


def test_ask_lethe_intent_empty_query():
    """Test AskLetheIntent with empty query."""
    event = {
        'request': {
            'type': 'IntentRequest',
            'intent': {
                'name': 'AskLetheIntent',
                'slots': {
                    'query': {}
                }
            }
        }
    }
    response = lambda_handler(event, None)
    
    assert "didn't catch" in response['response']['outputSpeech']['text'].lower()
    assert response['response']['shouldEndSession'] is False


def test_fallback_intent():
    """Test fallback intent."""
    event = {
        'request': {
            'type': 'IntentRequest',
            'intent': {
                'name': 'AMAZON.FallbackIntent'
            }
        }
    }
    response = lambda_handler(event, None)
    
    assert response['response']['shouldEndSession'] is False


def test_session_ended():
    """Test session ended request."""
    event = {
        'request': {
            'type': 'SessionEndedRequest',
            'reason': 'USER_INITIATED'
        }
    }
    response = lambda_handler(event, None)
    
    assert response['response']['shouldEndSession'] is True


def test_build_response():
    """Test response builder."""
    response = build_response("Hello", should_end_session=False)
    
    assert response['version'] == '1.0'
    assert response['response']['outputSpeech']['text'] == "Hello"
    assert response['response']['shouldEndSession'] is False
    assert 'reprompt' in response['response']


def test_build_response_with_card():
    """Test response builder with card."""
    response = build_response(
        "Hello",
        card_title="Test Card",
        card_content="Card content"
    )
    
    assert response['response']['card']['title'] == "Test Card"
    assert response['response']['card']['content'] == "Card content"


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
