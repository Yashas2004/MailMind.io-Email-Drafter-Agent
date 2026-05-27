"""Email Drafter Agent - Main Entry Point
Launcher and backward compatibility layer.

For best experience, run: streamlit run app.py
"""

import sys
import logging
from config import validate_config
from agent import create_agent_graph, run_agent_sync
from langchain_core.messages import HumanMessage

logger = logging.getLogger(__name__)


def run_cli_mode():
    """Run the agent in CLI mode for backward compatibility."""
    print("""
    ╔════════════════════════════════════════════════════════════╗
    ║          ✉️  EMAIL DRAFTER AGENT - CLI MODE  ✉️            ║
    ║                                                            ║
    ║  For the best experience, please run:                     ║
    ║  📱 streamlit run app.py                                  ║
    ║                                                            ║
    ║  Or continue with CLI mode below...                       ║
    ╚════════════════════════════════════════════════════════════╝
    """)
    
    print("\n💡 Welcome! I'm Drafter, your AI email assistant.")
    print("📝 Tell me about the email you'd like to draft.\n")
    
    try:
        # Initialize agent
        app = create_agent_graph()
        
        while True:
            try:
                # Get user input
                user_input = input("👤 You: ").strip()
                
                if not user_input:
                    print("⚠️  Please enter a message.\n")
                    continue
                
                if user_input.lower() in ["exit", "quit", "bye"]:
                    print("\n👋 Thank you for using Email Drafter! Goodbye!\n")
                    break
                
                # Get response
                print("\n🤖 Drafting... ", end="", flush=True)
                response = run_agent_sync(user_input, app)
                print("\b" * 15 + " " * 15 + "\b" * 15)  # Clear "Drafting..."
                
                print(f"🤖 Assistant: {response.content}\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Session interrupted. Goodbye!")
                break
            except Exception as e:
                logger.error(f"Error: {str(e)}")
                print(f"❌ Error: {str(e)}\n")
    
    except Exception as e:
        logger.error(f"Failed to initialize agent: {str(e)}")
        print(f"❌ Failed to initialize agent: {str(e)}")
        sys.exit(1)


def main():
    """Main entry point."""
    try:
        # Validate configuration
        validate_config()
    except ValueError as e:
        print(f"❌ Configuration Error: {e}")
        print("\nPlease set up your .env file:")
        print("  1. Copy .env.example to .env")
        print("  2. Add your OpenAI API key to .env")
        sys.exit(1)
    
    # Run CLI mode
    run_cli_mode()


if __name__ == "__main__":
    main()
