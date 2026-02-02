# Alexa Lethe Skill

An Alexa Custom Skill that provides voice access to Lethe, an AI executive assistant.

## Usage

Once installed, you can interact with Lethe via Alexa:

- "Alexa, ask Lethe what's on my calendar"
- "Alexa, tell Lethe to remind me about the meeting tomorrow"
- "Alexa, open Lethe" (starts a conversation)

## Architecture

```
User → Alexa → AWS Lambda → Lethe Backend → Response → Alexa → User
```

## Components

- `lambda/` - AWS Lambda function code (Python)
- `skill-package/` - Alexa skill configuration (interaction model, manifest)
- `infrastructure/` - CloudFormation/deployment scripts

## Setup

### Prerequisites

1. Amazon Developer Account
2. AWS Account (for Lambda)
3. Lethe backend endpoint

### Deployment

1. Deploy Lambda function to AWS
2. Create Alexa Skill in Developer Console
3. Link skill to Lambda function
4. Configure Lethe backend URL

## Development

### Local Testing

```bash
# Install dependencies
cd lambda
pip install -r requirements.txt

# Run tests
pytest
```

### Skill Testing

Use the Alexa Developer Console test simulator or an Echo device linked to your developer account.

## License

MIT
