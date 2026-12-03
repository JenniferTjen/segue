"""Friendly errors. Each maps to one of the designed states in Figma."""
from __future__ import annotations


class AppError(Exception):
    status_code = 400
    code = "error"
    message = "Something went wrong."

    def __init__(self, message: str | None = None):
        super().__init__(message or self.message)
        self.message = message or self.message


class NotConnected(AppError):
    status_code = 401
    code = "spotify_not_connected"
    message = "Connect Spotify to get started."


class NotConfigured(AppError):
    status_code = 503
    code = "spotify_not_configured"
    message = (
        "Spotify keys are missing. Copy .env.example to .env, add your client ID and secret, "
        "then restart the backend."
    )


class NoDevice(AppError):  # D1. No Spotify device
    status_code = 409
    code = "no_device"
    message = "Open Spotify on a device, then try again."


class PremiumNeeded(AppError):  # E5. Premium needed
    status_code = 403
    code = "premium_needed"
    message = "Spotify Premium is needed to play music from Segue."


class PlaybackFailed(AppError):
    status_code = 502
    code = "playback_failed"
    message = "Spotify could not play that. Try again."


class SetBuildFailed(AppError):  # D2. Could not build set
    status_code = 502
    code = "set_build_failed"
    message = "Could not build your set. Try again."


class NotFound(AppError):
    status_code = 404
    code = "not_found"
    message = "Not found."
