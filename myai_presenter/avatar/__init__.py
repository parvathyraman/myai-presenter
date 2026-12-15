from .base import AvatarProvider
from .did import DIDProvider
from .mock import MockProvider


def get_provider(name: str, settings) -> AvatarProvider:
    name = name.lower()
    if name == "d-id":
        if not settings.has_did:
            raise ValueError("DID_API_KEY is not set")
        return DIDProvider(settings)
    if name == "mock":
        return MockProvider(settings)
    raise ValueError(f"Unknown avatar provider: {name}")


__all__ = ["AvatarProvider", "DIDProvider", "MockProvider", "get_provider"]
