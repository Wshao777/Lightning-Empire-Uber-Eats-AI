"""Legacy entry point retired.

The former dispatch-oriented demo is no longer part of this project.
Run the local temperature scenario prototype described in README.md instead.
This module performs no platform requests, dispatch actions, or device control.
"""


def main() -> int:
    print(
        "This legacy dispatch entry point is retired. "
        "Run the local temperature simulator described in README.md."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
