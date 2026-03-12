import threading

_abort_event = threading.Event()

def reset_abort():
    """Call this when starting a new process."""
    _abort_event.clear()

def trigger_abort():
    """Call this to stop everything."""
    _abort_event.set()

def is_aborted():
    """Workers check this. Returns True if they should stop."""
    return _abort_event.is_set()