"""Tool definitions for the Email Drafter Agent."""

from langchain_core.tools import tool
from typing import Optional
import os
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

# Global state for document content
document_state = {
    "content": "",
    "subject": "",
    "recipient": "",
    "draft_type": "general"
}


@tool
def update_content(content: str) -> str:
    """Updates the email content with the provided text.
    
    Args:
        content: The new email content/body to update.
        
    Returns:
        Success message with current content preview.
    """
    try:
        document_state["content"] = content
        preview = content[:200] + "..." if len(content) > 200 else content
        logger.info(f"Document updated. Preview: {preview}")
        return f"✅ Email content updated successfully!\n\nCurrent Preview:\n{preview}"
    except Exception as e:
        logger.error(f"Error updating content: {str(e)}")
        return f"❌ Error updating content: {str(e)}"


@tool
def set_subject(subject: str) -> str:
    """Sets the email subject line.
    
    Args:
        subject: The email subject.
        
    Returns:
        Success message with the subject.
    """
    try:
        document_state["subject"] = subject
        logger.info(f"Subject set to: {subject}")
        return f"✅ Subject set to: {subject}"
    except Exception as e:
        logger.error(f"Error setting subject: {str(e)}")
        return f"❌ Error setting subject: {str(e)}"


@tool
def set_recipient(recipient: str) -> str:
    """Sets the email recipient information.
    
    Args:
        recipient: The recipient name or email address.
        
    Returns:
        Success message with the recipient.
    """
    try:
        document_state["recipient"] = recipient
        logger.info(f"Recipient set to: {recipient}")
        return f"✅ Recipient set to: {recipient}"
    except Exception as e:
        logger.error(f"Error setting recipient: {str(e)}")
        return f"❌ Error setting recipient: {str(e)}"


@tool
def get_current_draft() -> str:
    """Retrieves the current email draft with all components.
    
    Returns:
        The complete formatted draft.
    """
    try:
        draft = format_draft()
        logger.info("Current draft retrieved")
        return draft
    except Exception as e:
        logger.error(f"Error getting draft: {str(e)}")
        return f"❌ Error getting draft: {str(e)}"


def save_draft_file(filename: Optional[str] = None) -> str:
    """Internal function to save draft (non-tool version for UI).
    
    Args:
        filename: Optional custom filename. If not provided, uses timestamp.
        
    Returns:
        Success message with file path.
    """
    try:
        from config import OUTPUT_DIR
        
        # Generate filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"email_draft_{timestamp}.txt"
        
        # Ensure proper extension
        if not any(filename.endswith(ext) for ext in [".txt", ".md", ".html"]):
            filename += ".txt"
        
        # Full file path
        filepath = os.path.join(OUTPUT_DIR, filename)
        
        # Format and save the draft
        draft_content = format_draft()
        
        with open(filepath, 'w', encoding='utf-8') as file:
            file.write(draft_content)
        
        logger.info(f"Draft saved to: {filepath}")
        return f"✅ Email draft saved: {filename}"
    except Exception as e:
        logger.error(f"Error saving draft: {str(e)}")
        return f"❌ Error saving draft: {str(e)}"


@tool
def save_draft(filename: Optional[str] = None) -> str:
    """Saves the current email draft to a text file.
    
    Args:
        filename: Optional custom filename. If not provided, uses timestamp.
        
    Returns:
        Success message with file path.
    """
    return save_draft_file(filename)


def clear_draft_internal() -> None:
    """Internal function to clear draft (non-tool version for UI).
    
    Resets all document state without returning a Tool response.
    """
    try:
        document_state["content"] = ""
        document_state["subject"] = ""
        document_state["recipient"] = ""
        logger.info("Draft cleared")
    except Exception as e:
        logger.error(f"Error clearing draft: {str(e)}")


@tool
def clear_draft() -> str:
    """Clears all content and resets the draft for a new email.
    
    Returns:
        Success message.
    """
    try:
        clear_draft_internal()
        return "✅ Draft cleared. Ready for a new email!"
    except Exception as e:
        logger.error(f"Error clearing draft: {str(e)}")
        return f"❌ Error clearing draft: {str(e)}"


def format_draft() -> str:
    """Format the complete email draft for display/saving.
    
    Returns:
        Formatted email draft string.
    """
    lines = []
    
    if document_state["recipient"]:
        lines.append(f"To: {document_state['recipient']}")
    
    if document_state["subject"]:
        lines.append(f"Subject: {document_state['subject']}")
    
    lines.append("\n" + "="*50)
    
    if document_state["content"]:
        lines.append(document_state["content"])
    else:
        lines.append("[No content yet]")
    
    lines.append("="*50)
    
    return "\n".join(lines)


def get_document_state() -> dict:
    """Get current document state.
    
    Returns:
        Dictionary containing current draft state.
    """
    return document_state.copy()


def set_document_state(state: dict) -> None:
    """Set document state from dictionary.
    
    Args:
        state: Dictionary with document state.
    """
    global document_state
    document_state.update(state)


# Export tools list for agent
TOOLS = [
    update_content,
    set_subject,
    set_recipient,
    get_current_draft,
    save_draft,
    clear_draft
]
