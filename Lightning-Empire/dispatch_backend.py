"""Retired legacy dispatch backend.

This repository no longer implements delivery dispatch or platform integration.
The local temperature scenario prototype is under prototype/ and does not control
real equipment, weather, or global climate.
"""


class SinglePlatformDispatchBackend:
    """Compatibility stub: dispatch features have been retired."""

    def __init__(self, *_args, **_kwargs) -> None:
        raise RuntimeError(
            "Dispatch is retired. Use the local temperature scenario prototype instead."
        )
