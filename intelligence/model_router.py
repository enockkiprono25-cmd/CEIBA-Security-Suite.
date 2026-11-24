"""
CEIBA Intelligence Model Router

Routes messages between available intelligence providers.
"""

import os

from intelligence.identity import (
    CEIBA_DEFAULT_MODE,
    CEIBA_SUPPORTED_MODES
)


def get_available_providers():
    """Report which intelligence providers are configured."""

    cloud_enabled = (
        os.environ.get("CEIBA_ENABLE_CLOUD", "false").lower()
        == "true"
        and bool(os.environ.get("OPENAI_API_KEY"))
    )

    return {
        "rules": True,
        "local": False,
        "cloud": cloud_enabled
    }


def generate_response(
    message,
    username="User",
    mode=None,
    history=None,
    document_context=None
):
    """Generate a response using the selected intelligence provider."""

    if not isinstance(message, str) or not message.strip():
        raise ValueError("A valid message is required.")

    if mode is None:
        mode = CEIBA_DEFAULT_MODE

    if mode not in CEIBA_SUPPORTED_MODES:
        raise ValueError("Unsupported CEIBA intelligence mode.")

    providers = get_available_providers()

    # Automatic provider selection.
    if mode == "auto":

        if providers["cloud"]:
            mode = "cloud"
        else:
            mode = "rules"

    # Context-aware local rule-based engine.
    if mode == "rules":

        from intelligence.context_engine import (
            generate_contextual_response
        )

        contextual_reply = generate_contextual_response(
            message,
            username=username,
            history=history
        )

        if contextual_reply is not None:
            return contextual_reply

        from ai_engine import generate_response as rules_engine

        return rules_engine(
            message,
            username=username
        )

    # Online generative AI.
    if mode == "cloud":

        if not providers["cloud"]:
            raise RuntimeError(
                "Cloud AI is not enabled or configured."
            )

        from intelligence.cloud_engine import (
            generate_response as cloud_engine
        )

        return cloud_engine(
            message,
            username=username,
            history=history,
            document_context=document_context
        )

    # Future local model.
    if mode == "local":

        raise RuntimeError(
            "The local generative AI provider is not implemented yet."
        )

    raise RuntimeError("No compatible intelligence provider is available.")
