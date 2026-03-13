# JIRA Teams Bot

A sophisticated AI-powered bot that integrates Microsoft Teams with Atlassian JIRA, enabling seamless conversion of team conversations into structured JIRA tickets with intelligent analysis and automated task breakdown.

## 🚀 Features

- **AI-Powered Analysis**: Uses advanced AI (Claude/OpenAI) to analyze Teams conversations and extract actionable requirements
- **Intelligent Ticket Creation**: Automatically creates Epics, Stories, Sub-tasks, and QA tasks from natural language requests
- **Teams Integration**: Native Microsoft Teams bot with conversational interface
- **JIRA Integration**: Full JIRA API integration with support for custom fields and workflows
- **Context Management**: Maintains conversation context for multi-turn interactions
- **Product Context Awareness**: Understands product-specific terminology and requirements
- **Real-time Collaboration**: Supports team chats, personal chats, and group conversations

## 🏗️ Architecture

### Core Components

```
├── app.py                 # Main application server (aiohttp)
├── bot.py                 # Bot Framework implementation
├── jira_service.py        # JIRA API integration
├── ai_service.py          # AI analysis and ticket generation
├── context_manager.py     # Conversation context management
├── product_context.py     # Product-specific knowledge base
├── ticket_creator.py      # Ticket creation logic
└── find_epic_field.py     # JIRA field discovery utilities
```

### Data Flow

1. **Teams Message** → Bot Framework Adapter
2. **Intent Analysis** → AI Service (Claude/OpenAI)
3. **Ticket Structure** → Context Manager
4. **JIRA Creation** → JIRA Service API
5. **Response** → Teams via Bot Framework

## 📋 Prerequisites

- Python 3.9+
- Microsoft Azure Bot Service registration
- Atlassian JIRA instance with API access
- OpenAI API key (or Anthropic Claude)
- Microsoft Teams Developer account

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd jira-teams-bot
   ```

2. **Create virtual environment**
   ```bash
   python3 -m venv myenv
   source myenv/bin/activate  # On Windows: myenv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration**
   Create a `.env` file in the root directory:
   ```env
   # Bot Framework Configuration
   APP_ID=your-bot-app-id
   APP_PASSWORD=your-bot-password
   APP_TENANT_ID=your-tenant-id
   PORT=3978

   # JIRA Configuration
   JIRA_URL=https://your-domain.atlassian.net
   JIRA_EMAIL=your-email@domain.com
   JIRA_API_TOKEN=your-api-token
   JIRA_PROJECT_KEY=YOUR_PROJECT_KEY

   # AI Configuration
   OPENAI_API_KEY=your-openai-api-key
   OPENAI_MODEL=gpt-4o  # or claude-3-sonnet-20240229

   # Optional: Claude API (alternative to OpenAI)
   ANTHROPIC_API_KEY=your-anthropic-key
   ```

## ⚙️ Configuration

### Bot Framework Setup

1. Register a bot in [Azure Bot Service](https://portal.azure.com)
2. Note the App ID and Password
3. Configure messaging endpoint: `https://your-domain.com/api/messages`

### JIRA Setup

1. Generate API token in JIRA: Account Settings → Security → API tokens
2. Ensure the user has appropriate permissions in the target project
3. Identify your project key (e.g., "PROJ")

### Teams App Manifest

1. Update `jira_bot 2/manifest.json` with your bot's App ID
2. Add required icons (`color.png` and `outline.png`)
3. Package and upload to Teams Developer Portal

## 🚀 Running the Application

### Development Mode

```bash
python app.py
```

The bot will start on `http://localhost:3978`

### Health Check

Visit `http://localhost:3978/health` to verify the service is running.

### Testing

Run the test suite:
```bash
python -m pytest testing/
```

Or run individual tests:
```bash
python testing/test_jira.py
```

## 📖 Usage

### Bot Commands

- `help` - Show available commands
- `create ticket` - Interactive ticket creation
- `ai create [description]` - AI-powered ticket creation
- `smart create [description]` - Intelligent feature request analysis
- `test jira` - Test JIRA connectivity

### Example Conversation

```
User: ai create We need a new user authentication system with OAuth2 support

Bot: Analyzing your request...
     📘 Epic: User Authentication System
     📋 Story: Implement OAuth2 authentication
     🔧 Sub-tasks: Backend API, Frontend integration, Database schema
     🧪 QA tasks: Unit tests, Integration tests

User: approve

Bot: ✅ Created Epic: PROJ-101
     ✅ Created Story: PROJ-102
     ✅ Created 3 sub-tasks and 2 QA tasks
```

## 🌐 API Endpoints

- `POST /api/messages` - Bot Framework messaging endpoint
- `GET /health` - Health check endpoint

## 🚢 Deployment

### Azure Deployment

1. **App Service**
   ```bash
   az webapp up --name jira-teams-bot --resource-group myResourceGroup
   ```

2. **Environment Variables**
   Set the environment variables in Azure App Service configuration

3. **Bot Channel Registration**
   Update the messaging endpoint in Azure Bot Service

### Docker Deployment

```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
EXPOSE 3978

CMD ["python", "app.py"]
```

```bash
docker build -t jira-teams-bot .
docker run -p 3978:3978 jira-teams-bot
```

## 🔧 Development

### Project Structure

```
├── app.py                 # Main application
├── bot.py                 # Bot logic
├── services/             # Business logic services
├── testing/              # Test files
├── jira_bot 2/           # Teams app manifest
├── requirements.txt      # Python dependencies
└── README.MD            # This file
```

### Adding New Features

1. **Bot Commands**: Add to `bot.py` in the activity handler
2. **JIRA Operations**: Extend `jira_service.py`
3. **AI Features**: Modify `ai_service.py`
4. **Context**: Update `context_manager.py`

### Testing

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature-name`
3. Make your changes and add tests
4. Run tests: `python -m pytest`
5. Commit your changes: `git commit -am 'Add feature'`
6. Push to the branch: `git push origin feature-name`
7. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Troubleshooting

### Common Issues

1. **Bot not responding in Teams**
   - Verify messaging endpoint is accessible
   - Check Bot Framework credentials
   - Ensure Teams app is properly installed

2. **JIRA connection failed**
   - Validate API token and permissions
   - Check JIRA URL and project key
   - Verify network connectivity

3. **AI analysis not working**
   - Check API key validity
   - Verify model availability
   - Review API rate limits

### Logs

Enable debug logging by setting:
```python
logging.basicConfig(level=logging.DEBUG)
```

## 📞 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review Microsoft Bot Framework and JIRA API documentation

## 🔄 Version History

- **v1.0.0** - Initial release with AI-powered ticket creation
- **v1.1.0** - Added Teams integration and context management
- **v1.2.0** - Enhanced JIRA field support and custom workflows