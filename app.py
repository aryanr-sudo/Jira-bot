import os
import sys
import logging
from aiohttp import web
from dotenv import load_dotenv
from botbuilder.core import BotFrameworkAdapter, BotFrameworkAdapterSettings
from botbuilder.schema import Activity

# Enable logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

print("🔄 Starting JIRA PMO Bot application...")

# Load environment variables
load_dotenv()
print("✅ Environment variables loaded")

# Import bot
try:
    from bot import JiraPMOBot
    print("✅ Bot module imported")
except ImportError as e:
    print(f"❌ Error importing bot: {e}")
    sys.exit(1)

# Get configuration
APP_ID = os.getenv("APP_ID")
APP_PASSWORD = os.getenv("APP_PASSWORD")
APP_TENANT_ID = os.getenv("APP_TENANT_ID")
PORT = int(os.getenv("PORT", 3978))

# JIRA Configuration
JIRA_URL = os.getenv("JIRA_URL")
JIRA_EMAIL = os.getenv("JIRA_EMAIL")
JIRA_API_TOKEN = os.getenv("JIRA_API_TOKEN")
JIRA_PROJECT_KEY = os.getenv("JIRA_PROJECT_KEY")

# Claude API
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o")

print(f"\n{'='*60}")
print(f"📋 Configuration Check")
print(f"{'='*60}")

# Validate Teams Bot credentials
print(f"Teams Bot:")
print(f"   APP_ID: {APP_ID[:8]}... ({len(APP_ID) if APP_ID else 0} chars)" if APP_ID else "   APP_ID: ❌ NOT SET")
print(f"   APP_PASSWORD: {'*' * 20} ({len(APP_PASSWORD) if APP_PASSWORD else 0} chars)" if APP_PASSWORD else "   APP_PASSWORD: ❌ NOT SET")
print(f"   APP_TENANT_ID: {APP_TENANT_ID[:8]}... ({len(APP_TENANT_ID) if APP_TENANT_ID else 0} chars)" if APP_TENANT_ID else "   APP_TENANT_ID: Not set")
print(f"   PORT: {PORT}")

# Validate JIRA credentials
print(f"\nJIRA Configuration:")
print(f"   URL: {JIRA_URL}" if JIRA_URL else "   URL: ❌ NOT SET")
print(f"   Email: {JIRA_EMAIL}" if JIRA_EMAIL else "   Email: ❌ NOT SET")
print(f"   API Token: {'*' * 20} ({len(JIRA_API_TOKEN) if JIRA_API_TOKEN else 0} chars)" if JIRA_API_TOKEN else "   API Token: ❌ NOT SET")
print(f"   Project Key: {JIRA_PROJECT_KEY}" if JIRA_PROJECT_KEY else "   Project Key: ❌ NOT SET")

# Validate OpenAI API
print(f"\nOpenAI API:")
print(f"   API Key: {'*' * 20} ({len(OPENAI_API_KEY) if OPENAI_API_KEY else 0} chars)" if OPENAI_API_KEY else "   API Key: ❌ NOT SET")
print(f"   Model: {OPENAI_MODEL}")
print(f"{'='*60}\n")

# Check required credentials
missing_creds = []
if not APP_ID:
    missing_creds.append("APP_ID")
if not APP_PASSWORD:
    missing_creds.append("APP_PASSWORD")
if not JIRA_URL:
    missing_creds.append("JIRA_URL")
if not JIRA_EMAIL:
    missing_creds.append("JIRA_EMAIL")
if not JIRA_API_TOKEN:
    missing_creds.append("JIRA_API_TOKEN")
if not JIRA_PROJECT_KEY:
    missing_creds.append("JIRA_PROJECT_KEY")
if not OPENAI_API_KEY:
    missing_creds.append("OPENAI_API_KEY")

if missing_creds:
    print(f"❌ ERROR: Missing required credentials in .env file:")
    for cred in missing_creds:
        print(f"   - {cred}")
    print(f"\nPlease update your .env file with all required values.")
    sys.exit(1)

# Bot adapter settings
SETTINGS = BotFrameworkAdapterSettings(
    app_id="",
    app_password="",
    channel_auth_tenant=None
)

# Create adapter
try:
    ADAPTER = BotFrameworkAdapter(SETTINGS)
    print("✅ Bot Framework adapter created successfully")
except Exception as e:
    print(f"❌ Failed to create adapter: {e}")
    sys.exit(1)

# Create bot instance
try:
    BOT = JiraPMOBot()
    print("✅ JIRA PMO Bot instance created successfully")
except Exception as e:
    print(f"❌ Failed to create bot instance: {e}")
    print(f"   Make sure JIRA and Claude credentials are correct")
    sys.exit(1)

# Error handler for bot
async def on_error(context, error):
    """Handle bot errors"""
    print(f"❌ Error in bot: {error}", file=sys.stderr)
    logger.error(f"Bot error: {error}", exc_info=True)
    
    # Try to send error message to user
    try:
        await context.send_activity(
            "⚠️ Something went wrong processing your message. "
            "Please try again or contact support if the issue persists."
        )
    except:
        pass

ADAPTER.on_turn_error = on_error

# API endpoint for bot messages
async def messages(req: web.Request) -> web.Response:
    """
    Main bot endpoint - receives messages from Teams/Bot Framework
    """
    # Log incoming request
    logger.info(f"📨 Received request from {req.remote}")
    
    # Verify content type
    if req.content_type != "application/json":
        logger.warning(f"Invalid content type: {req.content_type}")
        return web.Response(status=415, text="Content-Type must be application/json")
    
    try:
        # Parse request body
        body = await req.json()
        
        # Log activity type and sender
        activity_type = body.get('type', 'unknown')
        from_info = body.get('from', {})
        from_name = from_info.get('name', 'unknown')
        
        logger.info(f"📦 Activity type: {activity_type} from {from_name}")
        
        # Deserialize activity
        activity = Activity().deserialize(body)
        
        # Get auth header
        auth_header = req.headers.get("Authorization", "")
        
        if not auth_header:
            logger.warning("No Authorization header present")
        
        # Process activity with bot
        async def call_bot(turn_context):
            await BOT.on_turn(turn_context)
        
        # Process the activity
        await ADAPTER.process_activity(activity, auth_header, call_bot)
        
        logger.info("✅ Message processed successfully")
        return web.Response(status=200)
    
    except ValueError as e:
        logger.error(f"Invalid JSON in request: {e}")
        return web.Response(status=400, text="Invalid JSON")
    
    except Exception as e:
        logger.error(f"Error processing message: {e}", exc_info=True)
        return web.Response(status=500, text="Internal server error")

# Health check endpoint
async def health(req: web.Request) -> web.Response:
    """Health check endpoint"""
    return web.Response(
        status=200,
        content_type="application/json",
        text='{"status": "healthy", "service": "JIRA PMO Bot"}'
    )

# Root endpoint
async def root(req: web.Request) -> web.Response:
    """Root endpoint"""
    return web.Response(
        status=200,
        content_type="text/html",
        text="""
        <html>
            <head><title>JIRA PMO Bot</title></head>
            <body>
                <h1>🤖 JIRA PMO Bot</h1>
                <p>AI-powered JIRA ticket management for Microsoft Teams</p>
                <h2>Status: ✅ Running</h2>
                <h3>Features:</h3>
                <ul>
                    <li>AI-powered ticket generation</li>
                    <li>Intelligent story breakdown</li>
                    <li>Automatic sub-task creation</li>
                    <li>Product-aware context (Indigo Mobile App)</li>
                </ul>
                <h3>Endpoints:</h3>
                <ul>
                    <li><code>/api/messages</code> - Bot messages endpoint</li>
                    <li><code>/health</code> - Health check</li>
                </ul>
            </body>
        </html>
        """
    )

# Create web application
app = web.Application()

# Add routes
app.router.add_post("/api/messages", messages)
app.router.add_get("/health", health)
app.router.add_get("/", root)

# Startup banner
print(f"\n{'='*60}")
print(f"🤖 JIRA PMO Bot Server")
print(f"{'='*60}")
print(f"📍 Listening on: http://0.0.0.0:{PORT}")
print(f"🔗 Bot Endpoint: http://localhost:{PORT}/api/messages")
print(f"❤️  Health Check: http://localhost:{PORT}/health")
print(f"{'='*60}")
print(f"\n✅ Bot is ready to receive messages!")
print(f"📱 Configure your messaging endpoint in Azure:")
print(f"   https://your-ngrok-url.ngrok-free.app/api/messages")
print(f"\n💡 Press Ctrl+C to stop the server\n")

if __name__ == "__main__":
    try:
        # Run the web application
        web.run_app(
            app,
            host="0.0.0.0",
            port=PORT,
            print=None  # Suppress default aiohttp startup message
        )
    except KeyboardInterrupt:
        print("\n\n👋 Bot server stopped by user")
    except Exception as e:
        print(f"\n\n❌ Server error: {e}")
        logger.error(f"Server error: {e}", exc_info=True)
        sys.exit(1)