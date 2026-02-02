# Alexa Lethe Skill Setup Guide

This guide walks through setting up the Alexa skill from scratch.

## Prerequisites

1. **Amazon Developer Account** - https://developer.amazon.com
2. **AWS Account** - https://aws.amazon.com (for Lambda)
3. **Lethe Backend** - A running Lethe instance with an HTTP endpoint

## Step 1: Create AWS Lambda Function

### Option A: AWS Console (Easiest)

1. Go to AWS Lambda Console: https://console.aws.amazon.com/lambda
2. Click "Create function"
3. Choose "Author from scratch"
4. Settings:
   - Function name: `alexa-lethe-skill`
   - Runtime: Python 3.11
   - Architecture: x86_64
5. Click "Create function"

### Option B: AWS CLI

```bash
# Create deployment package
cd lambda
zip -r ../deployment.zip .

# Create function
aws lambda create-function \
  --function-name alexa-lethe-skill \
  --runtime python3.11 \
  --handler lambda_function.lambda_handler \
  --zip-file fileb://../deployment.zip \
  --role arn:aws:iam::ACCOUNT_ID:role/lambda-basic-execution
```

## Step 2: Configure Lambda Function

### Add Environment Variables

In the Lambda console, go to Configuration > Environment variables:

| Key | Value | Description |
|-----|-------|-------------|
| `LETHE_BACKEND_URL` | `https://your-lethe-instance/api/message` | Your Lethe API endpoint |
| `LETHE_API_KEY` | (optional) | API key if your backend requires auth |

### Add Alexa Trigger

1. In Lambda console, click "Add trigger"
2. Select "Alexa Skills Kit"
3. Skill ID verification: Disable (for development) or add your skill ID
4. Click "Add"

### Note the Lambda ARN

Copy the ARN from the top right - you'll need it for the skill configuration.
Format: `arn:aws:lambda:us-east-1:123456789:function:alexa-lethe-skill`

## Step 3: Create Alexa Skill

### Using Alexa Developer Console

1. Go to https://developer.amazon.com/alexa/console/ask
2. Click "Create Skill"
3. Settings:
   - Skill name: "Lethe Assistant"
   - Primary locale: English (UK) or English (US)
   - Model: Custom
   - Hosting: Provision your own
4. Click "Create skill"
5. Choose "Start from Scratch" template

### Configure Invocation Name

1. Go to "Invocations" > "Skill Invocation Name"
2. Set to: `lethe`
3. Save

### Configure Interaction Model

1. Go to "Interaction Model" > "JSON Editor"
2. Paste contents of `skill-package/interactionModels/custom/en-GB.json`
3. Click "Save Model"
4. Click "Build Model" (wait for completion)

### Configure Endpoint

1. Go to "Endpoint"
2. Select "AWS Lambda ARN"
3. Default Region: Paste your Lambda ARN
4. Save Endpoints

## Step 4: Test the Skill

### In Developer Console

1. Go to "Test" tab
2. Enable testing: "Development"
3. Type or say: "ask lethe what time is it"

### On Echo Device

If you have an Echo linked to your developer account, just say:
- "Alexa, open Lethe"
- "Alexa, ask Lethe what's on my calendar"

## Step 5: Configure Lethe Backend

Your Lethe backend needs an endpoint that:

1. Accepts POST requests with JSON body:
```json
{
  "message": "user's question",
  "source": "alexa"
}
```

2. Returns JSON response:
```json
{
  "response": "Lethe's answer to speak"
}
```

### Example Endpoint (Flask)

```python
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route('/api/alexa', methods=['POST'])
def alexa_webhook():
    data = request.json
    user_message = data.get('message', '')
    
    # Process with your Lethe instance
    response = process_with_lethe(user_message)
    
    return jsonify({'response': response})
```

## Troubleshooting

### "There was a problem with the requested skill's response"

- Check Lambda CloudWatch logs
- Verify Lambda has correct permissions
- Check timeout (increase to 10 seconds)

### Skill not responding

- Verify Lambda trigger is configured
- Check skill endpoint ARN matches Lambda ARN
- Rebuild interaction model

### Backend connection issues

- Verify LETHE_BACKEND_URL is correct
- Check backend is publicly accessible
- Verify SSL certificate is valid

## Security Notes

- Keep your Lambda function private (don't expose publicly)
- Use environment variables for secrets
- Consider adding account linking for user identification
- Enable Alexa skill ID verification in production

## Next Steps

- Add account linking for personalization
- Implement session management for conversations
- Add visual responses for Echo Show devices
- Set up monitoring and alerting
