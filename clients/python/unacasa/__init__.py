"""unacasa API client: the public data of every building, home and plot of Spain. Standard library only."""
from .client import Unacasa, UnacasaError, Quota

__all__ = ["Unacasa", "UnacasaError", "Quota"]
__version__ = "0.1.0"
