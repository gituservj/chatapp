# Late-In Exception Management System

AI-powered chat system comparing Fine-Tuned vs Base Model performance for late-in exception management.

## 🚀 Features

- **Dual AI Model Support**: Compare Azure OpenAI fine-tuned model vs OpenAI base model
- **Intelligent Function Detection**: Automatic routing and parameter normalization
- **PostgreSQL Integration**: Azure AD authentication with real-time queries
- **Web Chat Interfaces**: Separate UIs for both models
- **Smart Parsing**: Station code extraction, employee name parsing, date handling
- **Dynamic Filtering**: By station, employee, date, late minutes, and more

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL database
- Azure OpenAI account (for fine-tuned model)
- OpenAI API account (for base model)
- Azure CLI (for database authentication)

## 🔧 Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure API Keys

**IMPORTANT**: Never commit API keys to git. Set them as environment variables:

```bash
# Azure OpenAI (Fine-Tuned Model)
export AZURE_OPENAI_ENDPOINT="your-azure-endpoint"
export AZURE_OPENAI_API_KEY="your-azure-api-key"
export AZURE_OPENAI_MODEL="your-fine-tuned-model-name"

# OpenAI API (Base Model)
export OPENAI_API_KEY="your-openai-api-key"
export OPENAI_MODEL="gpt-4o-mini"

# Database
export DB_HOST="your-db-host"
export DB_USER="your-db-user"
export DB_NAME="your-db-name"
```

### 3. Update Configuration

Edit `chat_backend.py` to use environment variables instead of hardcoded values.

### 4. Run the Application

```bash
python3 chat_backend.py
```

Server will start on `http://localhost:5001`

## 🌐 Access

- **Fine-Tuned Model**: http://localhost:5001/finetuned
- **Base Model**: http://localhost:5001/base
- **Health Check**: http://localhost:5001/api/health

## 📊 Architecture

See `architecture_diagram.xml` and `user_flow_diagram.xml` (open in draw.io)

## 📚 Documentation

- `/docs/` - Complete documentation
- `API_METHODS.md` - Available API methods
- `/docs/QUICK_START.md` - Quick start guide

## 🔐 Security

- API keys should be stored in environment variables
- Azure AD authentication for database
- SSL/TLS encryption enabled
- Never commit sensitive data to git

## 🧪 Testing

Try these queries to compare models:
- "Show me late-in records for Atlanta"
- "James Rodriguez LAS"
- "give late in greater than 30 mins"
- "Get records for Emily Davis"

## 📁 Project Structure

```
├── chat_backend.py          # Main Flask backend
├── finetuned.html          # Fine-tuned model UI
├── basemodel.html          # Base model UI
├── chat-finetuned.js       # Fine-tuned frontend logic
├── chat-base.js            # Base model frontend logic
├── chat-styles.css         # Shared styles
├── training_data/          # Training datasets
├── docs/                   # Documentation
├── archive/                # Archived scripts
└── teams/                  # Teams integration files
```

## 🤝 Contributing

1. Never commit API keys or sensitive data
2. Use environment variables for configuration
3. Test both models before committing
4. Update documentation for new features

## 📝 License

Internal use only - iLink Systems Inc.

## 🆘 Support

For issues or questions, contact the development team.
