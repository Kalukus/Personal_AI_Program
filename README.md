# Claude-Powered Discord Bot

A self-hosted Discord chatbot powered by Anthropic's Claude AI. The bot responds to mentions and direct messages with intelligent, context-aware responses.

## Features

- 🤖 Powered by Claude Sonnet 4.5 (latest model)
- 💬 Responds to @mentions in servers and all DMs
- 🧠 Maintains conversation context per channel/DM
- 📝 Handles long responses by splitting them appropriately
- 🔄 Runs continuously as a systemd service
- 🔒 Secure configuration with environment variables

## Prerequisites

- Linux server (Ubuntu, Debian, RHEL, etc.)
- Python 3.8 or higher
- Discord Bot Token
- Anthropic API Key

## Setup Instructions

### 1. Create a Discord Bot

1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Click "New Application" and give it a name
3. Go to the "Bot" tab and click "Add Bot"
4. Under "Privileged Gateway Intents", enable:
   - Message Content Intent
   - Server Members Intent (optional)
5. Copy your bot token (you'll need this later)
6. Go to "OAuth2" → "URL Generator"
7. Select scopes: `bot`
8. Select bot permissions: `Send Messages`, `Read Message History`, `Read Messages/View Channels`
9. Copy the generated URL and open it in a browser to invite the bot to your server

### 2. Get an Anthropic API Key

1. Go to [Anthropic Console](https://console.anthropic.com/)
2. Sign up or log in
3. Navigate to API Keys
4. Create a new API key and copy it

### 3. Install the Bot on Your Server

```bash
# Clone or upload these files to your server
cd ~
mkdir claude-discord-bot
cd claude-discord-bot

# Upload the files: discord_bot.py, requirements.txt, .env.example

# Create a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 4. Configure the Bot

```bash
# Copy the example environment file
cp .env.example .env

# Edit the .env file with your credentials
nano .env
```

Add your tokens:
```
DISCORD_TOKEN=your_actual_discord_bot_token
ANTHROPIC_API_KEY=your_actual_anthropic_api_key
```

### 5. Test the Bot

```bash
# Make sure you're in the virtual environment
source venv/bin/activate

# Run the bot
python discord_bot.py
```

If everything is configured correctly, you should see:
```
Starting Discord bot...
[Bot Name] has connected to Discord!
Bot is in X guilds
```

Test by:
- Sending a DM to your bot
- Mentioning your bot in a server channel: `@YourBot hello!`

Press `Ctrl+C` to stop the bot.

### 6. Set Up as a Systemd Service (Run Continuously)

Create a systemd service file:

```bash
sudo nano /etc/systemd/system/claude-discord-bot.service
```

Add the following content (adjust paths to match your setup):

```ini
[Unit]
Description=Claude Discord Bot
After=network.target

[Service]
Type=simple
User=YOUR_USERNAME
WorkingDirectory=/home/YOUR_USERNAME/claude-discord-bot
Environment="PATH=/home/YOUR_USERNAME/claude-discord-bot/venv/bin"
ExecStart=/home/YOUR_USERNAME/claude-discord-bot/venv/bin/python /home/YOUR_USERNAME/claude-discord-bot/discord_bot.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

**Important**: Replace `YOUR_USERNAME` with your actual Linux username (run `whoami` to find it).

Enable and start the service:

```bash
# Reload systemd to recognize the new service
sudo systemctl daemon-reload

# Enable the service to start on boot
sudo systemctl enable claude-discord-bot

# Start the service
sudo systemctl start claude-discord-bot

# Check status
sudo systemctl status claude-discord-bot
```

### 7. Manage the Service

```bash
# Stop the bot
sudo systemctl stop claude-discord-bot

# Restart the bot
sudo systemctl restart claude-discord-bot

# View logs
sudo journalctl -u claude-discord-bot -f

# View recent logs
sudo journalctl -u claude-discord-bot -n 100
```

## Usage

Once running, the bot will:

1. **Respond to DMs**: Send any message to the bot in a private message
2. **Respond to mentions**: Tag the bot in any channel: `@YourBot what's the weather like?`
3. **Maintain context**: The bot remembers the last 10 messages in each conversation

## Customization

Edit `discord_bot.py` to customize:

- `CLAUDE_MODEL`: Change to a different Claude model (e.g., `claude-opus-4-5-20251101` for Opus)
- `MAX_HISTORY`: Number of messages to remember per conversation
- `MAX_MESSAGE_LENGTH`: Discord's character limit (2000 is the max)

## Troubleshooting

### Bot doesn't respond
- Check that Message Content Intent is enabled in Discord Developer Portal
- Verify your bot has permission to read and send messages in the channel
- Check logs: `sudo journalctl -u claude-discord-bot -n 50`

### "Error calling Claude API"
- Verify your Anthropic API key is correct and has credits
- Check your internet connection
- View detailed error in logs

### Service won't start
- Check file paths in the service file are correct
- Ensure the .env file exists and has the correct permissions
- Check logs: `sudo journalctl -u claude-discord-bot -n 50`

### Permission denied errors
- Make sure the user specified in the service file owns the bot directory
- Run: `sudo chown -R YOUR_USERNAME:YOUR_USERNAME ~/claude-discord-bot`

## Cost Considerations

The Anthropic API is pay-per-use. Monitor your usage at [console.anthropic.com](https://console.anthropic.com/). 

Approximate costs (as of the latest pricing):
- Claude Sonnet 4.5: $3 per million input tokens, $15 per million output tokens
- A typical conversation message might use 500-2000 tokens

Consider implementing rate limiting for public bots to control costs.

## Security Notes

- Never commit your `.env` file to version control
- Keep your API keys secret
- Consider implementing command prefixes to prevent accidental triggers
- Run the bot under a non-root user
- Regularly update dependencies: `pip install -r requirements.txt --upgrade`

## License

This is a template project. Use and modify as needed for your purposes.

## Support

For issues with:
- **Discord.py**: https://discordpy.readthedocs.io/
- **Anthropic API**: https://docs.anthropic.com/
- **This bot**: Check the troubleshooting section above
