from __future__ import annotations

import asyncio
import logging


def apply_webrtc_runtime_patch() -> None:
    """Guard Windows WebRTC cleanup paths that can retry after a UDP socket closes."""
    if getattr(apply_webrtc_runtime_patch, "_applied", False):
        return
    apply_webrtc_runtime_patch._applied = True

    if hasattr(asyncio, "WindowsSelectorEventLoopPolicy"):
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

    logging.getLogger("aioice").setLevel(logging.CRITICAL)
    logging.getLogger("aiortc").setLevel(logging.CRITICAL)
    logging.getLogger("streamlit_webrtc").setLevel(logging.ERROR)

    _patch_selector_datagram_sendto()
    _patch_aioice_transaction_retry()


def _patch_selector_datagram_sendto() -> None:
    try:
        from asyncio.selector_events import _SelectorDatagramTransport
    except Exception:
        return

    if getattr(_SelectorDatagramTransport, "_career_patch_applied", False):
        return

    original_sendto = _SelectorDatagramTransport.sendto

    def safe_sendto(self, data, addr=None):
        if getattr(self, "_sock", None) is None or getattr(self, "_loop", None) is None:
            return None
        loop = getattr(self, "_loop", None)
        if loop and loop.is_closed():
            return None
        try:
            return original_sendto(self, data, addr)
        except AttributeError as exc:
            if "sendto" in str(exc) or "call_exception_handler" in str(exc):
                return None
            raise
        except (RuntimeError, OSError):
            return None

    _SelectorDatagramTransport.sendto = safe_sendto
    _SelectorDatagramTransport._career_patch_applied = True


def _patch_aioice_transaction_retry() -> None:
    try:
        import aioice.stun as stun
    except Exception:
        return

    transaction = getattr(stun, "Transaction", None)
    if transaction is None or getattr(transaction, "_career_patch_applied", False):
        return

    original_retry = transaction._Transaction__retry

    def safe_retry(self):
        future = getattr(self, "_Transaction__future", None)
        if future is not None and future.done():
            return None

        protocol = getattr(self, "_Transaction__protocol", None)
        transport = getattr(protocol, "transport", None)
        if transport is None:
            _finish_stun_transaction(stun, future)
            return None

        if getattr(transport, "_sock", object()) is None or getattr(transport, "_loop", object()) is None:
            _finish_stun_transaction(stun, future)
            return None

        loop = getattr(transport, "_loop", None)
        if loop and loop.is_closed():
            _finish_stun_transaction(stun, future)
            return None

        try:
            return original_retry(self)
        except AttributeError as exc:
            if "sendto" in str(exc) or "call_exception_handler" in str(exc):
                _finish_stun_transaction(stun, future)
                return None
            raise
        except (RuntimeError, OSError):
            _finish_stun_transaction(stun, future)
            return None

    transaction._Transaction__retry = safe_retry
    transaction._career_patch_applied = True


def _finish_stun_transaction(stun, future) -> None:
    if future is None or future.done():
        return
    try:
        future.set_exception(stun.TransactionTimeout())
    except Exception:
        future.cancel()
