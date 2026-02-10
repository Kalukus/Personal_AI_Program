#!/usr/bin/env python3
"""
Discord bot powered by Claude AI
Responds to mentions and direct messages with AI-generated responses
"""

import os
import discord
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configuration
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')
MAX_MESSAGE_LENGTH = 2000  # Discord's character limit
CLAUDE_MODEL = "claude-sonnet-4-5-20250929"  # Latest Sonnet model

# Initialize clients
intents = discord.Intents.default()
intents.message_content = True
intents.messages = True
client = discord.Client(intents=intents)
anthropic = Anthropic(api_key=ANTHROPIC_API_KEY)

# Store conversation history per channel (limited to prevent token overflow)
conversation_history = {}
MAX_HISTORY = 10  # Keep last 10 messages per channel


def get_conversation_key(message):
    """Generate a unique key for each conversation context"""
    if isinstance(message.channel, discord.DMChannel):
        return f"dm_{message.author.id}"
    else:
        return f"channel_{message.channel.id}"


def add_to_history(key, role, content):
    """Add a message to conversation history"""
    if key not in conversation_history:
        conversation_history[key] = []
    
    conversation_history[key].append({"role": role, "content": content})
    
    # Keep only recent messages
    if len(conversation_history[key]) > MAX_HISTORY * 2:
        conversation_history[key] = conversation_history[key][-MAX_HISTORY * 2:]


async def get_claude_response(user_message, conv_key):
    """Get response from Claude API"""
    try:
        # Add user message to history
        add_to_history(conv_key, "user", user_message)
        
        # Get messages for this conversation
        messages = conversation_history.get(conv_key, [])
        
        # Call Claude API
        response = anthropic.messages.create(
            model=CLAUDE_MODEL,
            max_tokens=1024,
            messages=messages
        )
        
        # Extract response text
        response_text = response.content[0].text
        
        # Add assistant response to history
        add_to_history(conv_key, "assistant", response_text)
        
        return response_text
    
    except Exception as e:
        print(f"Error calling Claude API: {e}")
        return f"Sorry, I encountered an error: {str(e)}"


def split_message(text, max_length=MAX_MESSAGE_LENGTH):
    """Split long messages into chunks that fit Discord's limit"""
    if len(text) <= max_length:
        return [text]
    
    chunks = []
    current_chunk = ""
    
    # Split by paragraphs first
    paragraphs = text.split('\n\n')
    
    for para in paragraphs:
        if len(current_chunk) + len(para) + 2 <= max_length:
            current_chunk += para + '\n\n'
        else:
            if current_chunk:
                chunks.append(current_chunk.strip())
            
            # If single paragraph is too long, split by sentences
            if len(para) > max_length:
                sentences = para.split('. ')
                for sentence in sentences:
                    if len(current_chunk) + len(sentence) + 2 <= max_length:
                        current_chunk += sentence + '. '
                    else:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                        current_chunk = sentence + '. '
            else:
                current_chunk = para + '\n\n'
    
    if current_chunk:
        chunks.append(current_chunk.strip())
    
    return chunks


@client.event
async def on_ready():
    """Called when bot is ready"""
    print(f'{client.user} has connected to Discord!')
    print(f'Bot is in {len(client.guilds)} guilds')


@client.event
async def on_message(message):
    """Handle incoming messages"""
    # Ignore messages from the bot itself
    if message.author == client.user:
        return
    
    # Check if bot should respond
    should_respond = False
    user_message = message.content
    
    # Respond to DMs
    if isinstance(message.channel, discord.DMChannel):
        should_respond = True
    
    # Respond to mentions
    elif client.user in message.mentions:
        should_respond = True
        # Remove the mention from the message
        user_message = message.content.replace(f'<@{client.user.id}>', '').strip()
        user_message = user_message.replace(f'<@!{client.user.id}>', '').strip()
    
    if should_respond and user_message:
        # Show typing indicator
        async with message.channel.typing():
            # Get conversation key
            conv_key = get_conversation_key(message)
            
            # Get Claude's response
            response = await get_claude_response(user_message, conv_key)
            
            # Split and send response
            chunks = split_message(response)
            for chunk in chunks:
                await message.channel.send(chunk)


@client.event
async def on_error(event, *args, **kwargs):
    """Handle errors"""
    print(f'Error in {event}:')
    import traceback
    traceback.print_exc()


def main():
    """Main entry point"""
    if not DISCORD_TOKEN:
        print("Error: DISCORD_TOKEN not found in environment variables")
        return
    
    if not ANTHROPIC_API_KEY:
        print("Error: ANTHROPIC_API_KEY not found in environment variables")
        return
    
    print("Starting Discord bot...")
    client.run(DISCORD_TOKEN)


if __name__ == "__main__":
    main()
