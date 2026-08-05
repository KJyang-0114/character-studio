"""Data models with lazy package-level exports.

Importing ``app.models.analysis`` should not construct every unrelated model.
Package-level names remain available for existing callers through ``__getattr__``.
"""

from importlib import import_module

_EXPORTS = {
    "ModelProvider": "config",
    "ApiConfig": "config",
    "ApiConfigResponse": "config",
    "ApiKeyValidationRequest": "config",
    "ApiKeyValidationResponse": "config",
    "CharacterInfo": "character",
    "Character": "character",
    "CharacterCreate": "character",
    "CharacterUpdate": "character",
    "CharacterListResponse": "character",
    "LanguageFingerprint": "analysis",
    "PersonalityTrait": "analysis",
    "DialogueExample": "analysis",
    "AnalysisResult": "analysis",
    "ParsedMessage": "analysis",
    "ParsedConversation": "analysis",
    "GeneratedPrompt": "analysis",
}

__all__ = list(_EXPORTS)


def __getattr__(name: str):
    module_name = _EXPORTS.get(name)
    if module_name is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(import_module(f"{__name__}.{module_name}"), name)
    globals()[name] = value
    return value
