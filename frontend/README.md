# Insurance Claims Assistant - Frontend

Professional web interface for insurance agents to process claims using AI assistance powered by Amazon Bedrock AgentCore.

## Features

### 🎨 Modern UI Design
- **Clean & Professional**: Gradient-based design with purple theme
- **Responsive Layout**: Works on desktop, tablet, and mobile devices
- **Real-time Chat**: WebSocket-based instant messaging
- **Typing Indicators**: Visual feedback during AI processing
- **Message Formatting**: Rich text with claim IDs, policy numbers, and amounts highlighted

### 🛡️ Insurance-Specific Features
- **Claim ID Highlighting**: Automatic formatting for CLM-XXXX-XXX patterns
- **Policy Number Display**: Special styling for POL-XXXXXX patterns
- **Amount Formatting**: Currency values highlighted in orange
- **Quick Actions Sidebar**: Common tasks readily accessible
- **Agent Dashboard**: Stats showing active and pending claims

### 💬 Chat Capabilities
- Analyze fraud risk for claims
- Validate policy coverage
- Check claim status
- List and filter claims
- Review customer history

### 🔐 Authentication
- Simple login for development/testing
- Session-based authentication
- CSRF protection
- Optional Cognito integration for production

## Architecture

```
┌─────────────────┐
│  Web Browser    │
│  (Insurance     │
│   Agent)        │
└────────┬────────┘
         │ WebSocket
         │ (Real-time)
         ▼
┌─────────────────┐
│  FastAPI        │
│  Frontend       │
│  Server         │
└────────┬────────┘
         │ boto3
         │ invoke_agent_runtime
         ▼
┌─────────────────┐
│  Bedrock        │
│  AgentCore      │
│  Runtime        │
└────────┬────────┘
         │ MCP Protocol
         ▼
┌─────────────────┐
│  Lambda         │
│  MCP Tools      │
│  (Claims)       │
└─────────────────┘
```

## Installation

### Prerequisites
- Python 3.12+
- AWS credentials configured
- Agent Runtime deployed (see agent-runtime/)

### Setup

1. **Install dependencies**:
```bash
cd frontend
pip install -r requirements.txt
```

2. **Configure environment**:
```bash
cp .env.example .env
# Edit .env with your settings:
# - AWS_REGION
# - AGENT_ARN (from agent-runtime deployment)
```

3. **Run the application**:
```bash
python main.py
```

4. **Access the interface**:
```
http://localhost:8000
```

## Usage

### Login
1. Navigate to `http://localhost:8000`
2. Enter any Agent ID (e.g., "agent001")
3. Enter any password (demo mode)
4. Click "Sign In"

### Chat Interface
- **Type messages** in the input box at the bottom
- **Press Enter** to send (Shift+Enter for new line)
- **View responses** in real-time with typing indicators
- **Clear chat** using the 🗑️ button in the header

### Example Queries
```
Check fraud risk for claim CLM-2024-001
Validate coverage for policy POL-123456
What is the status of claim CLM-2024-002?
List all pending claims
Show me claims with high fraud risk
```

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `AWS_REGION` | AWS region for Bedrock | `us-west-2` |
| `AGENT_ARN` | Bedrock AgentCore runtime ARN | Required |
| `HOST` | Server host | `127.0.0.1` |
| `PORT` | Server port | `8000` |
| `CORS_ORIGINS` | Allowed CORS origins | `http://localhost:8000` |

### Optional Cognito (Production)
For production deployments, configure Cognito authentication:
- `COGNITO_DOMAIN`
- `COGNITO_CLIENT_ID`
- `COGNITO_CLIENT_SECRET`
- `COGNITO_REDIRECT_URI`
- `COGNITO_LOGOUT_URI`
- `COGNITO_USER_POOL_ID`

## Docker Deployment

### Build Image
```bash
docker build -t insurance-claims-frontend .
```

### Run Container
```bash
docker run -p 8000:8000 \
  -e AWS_REGION=us-west-2 \
  -e AGENT_ARN=arn:aws:bedrock-agentcore:... \
  -e AWS_ACCESS_KEY_ID=your-key \
  -e AWS_SECRET_ACCESS_KEY=your-secret \
  insurance-claims-frontend
```

## File Structure

```
frontend/
├── main.py                 # FastAPI application
├── auth.py                 # Authentication module
├── requirements.txt        # Python dependencies
├── Dockerfile             # Container definition
├── .env.example           # Configuration template
├── templates/
│   ├── chat.html         # Main chat interface
│   └── simple_login.html # Login page
└── static/
    └── css/
        └── styles.css    # Professional styling
```

## UI Components

### Sidebar
- **Logo Section**: Branding with shield icon
- **User Info**: Agent avatar, name, and role
- **Menu Items**: Navigation (Chat, Dashboard, Claims)
- **Quick Actions**: Common tasks list
- **Stats Box**: Active and pending claims count

### Chat Area
- **Header**: Title with subtitle and clear button
- **Messages**: Scrollable chat history with avatars
- **Input**: Multi-line textarea with send button
- **Typing Indicator**: Animated dots during processing

### Message Types
- **User**: Purple gradient background, right-aligned
- **Assistant**: White background with shadow, left-aligned
- **System**: Teal background with green border
- **Error**: Red background with red border

## Styling

### Color Scheme
- **Primary**: Purple gradient (#667eea → #764ba2)
- **Secondary**: Green (#48bb78)
- **Accent**: Orange (#ed8936)
- **Danger**: Red (#f56565)
- **Warning**: Yellow (#ecc94b)

### Typography
- **Font**: System fonts (San Francisco, Segoe UI, Roboto)
- **Sizes**: 13-24px range
- **Weights**: 400 (normal), 600 (semibold), 700 (bold)

## Development

### Hot Reload
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### Debug Mode
Set logging level in `main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Custom Styling
Edit `static/css/styles.css` to customize:
- Colors (`:root` variables)
- Layout (flexbox/grid)
- Animations (keyframes)
- Responsive breakpoints

## Security

### Production Checklist
- [ ] Enable Cognito authentication
- [ ] Use HTTPS (TLS/SSL certificates)
- [ ] Set secure session keys
- [ ] Configure CORS properly
- [ ] Use IAM roles (not access keys)
- [ ] Enable CloudWatch logging
- [ ] Implement rate limiting
- [ ] Add input validation
- [ ] Sanitize user inputs
- [ ] Use environment variables (not hardcoded secrets)

## Troubleshooting

### WebSocket Connection Failed
- Check AGENT_ARN is correct
- Verify AWS credentials
- Ensure agent runtime is deployed
- Check network/firewall settings

### Authentication Issues
- Verify session middleware is configured
- Check CSRF token generation
- Clear browser cookies/cache

### Styling Not Loading
- Verify static files directory exists
- Check file paths in templates
- Clear browser cache
- Inspect browser console for errors

## Support

For issues or questions:
1. Check agent-runtime logs in CloudWatch
2. Review Lambda function logs
3. Inspect browser console (F12)
4. Verify DynamoDB table data
5. Test MCP tools directly

## License

This frontend is part of the Insurance Claims Agent system built with Amazon Bedrock AgentCore.
