"""Local MC01 single-edge contest. Peer inputs are wire bytes only."""

from __future__ import annotations

import secrets
from collections.abc import Callable

from . import data_availability as da
from . import sampled_challenge as lc
from .contracts.watcher_incentives import K, PREP, WINDOW, Funds, seat_id


class Contest:
    """One offer from the canonical tip. The trusted local driver authenticates seats."""

    def __init__(self, checkpoint: lc.FullCheckpoint, offer: bytes, *,
                 draw: Callable[[int], bytes] = secrets.token_bytes):
        self._window = da.Window(checkpoint, WINDOW, K, min(8, checkpoint.tip.side**2//64), draw=draw)
        self.requests = self._window.begin(offer)
        self._funds: Funds | None = None
        self._slot = 1
        self._status = "proposed"

    @property
    def funds(self) -> Funds | None:
        return self._funds

    @property
    def status(self) -> str:
        return self._status

    @property
    def slot(self) -> int:
        return self._slot

    @property
    def canonical(self) -> lc.FullCheckpoint:
        return self._window.canonical

    def admit(self, proof: bytes, light: bytes, slab: bytes) -> bool:
        if self._status != "proposed":
            return False
        self._status = "unadmitted"
        if not self._window.answer(proof, light, slab):
            return False
        self._funds = Funds()
        self._status = "pending"
        return True

    def claim(self) -> tuple[bytes, bytes]:
        if self._status != "pending":
            raise ValueError("no pinned claim")
        return self._window.fetch(self._window.head)

    def post(self, seat: int, proof: bytes) -> str:
        """Only the first in-window request of each authenticated seat can settle."""
        seat_id(seat)
        book = self._funds
        if (self._status != "pending" or book is None or self._slot <= PREP
                or book.seats[seat] == 0):
            return "ignored"
        if not self._window.post(proof):
            self._funds = book.false(seat)
            return "false"
        self._funds = book.proved(seat)
        self._status = "proved"
        return self._status

    def close(self) -> str:
        if self._status != "pending" or self._funds is None:
            return self._status
        result = self._window.close()
        if result == "waiting":
            self._slot += 1
        else:
            self._funds = self._funds.mature(result)
            self._status = result
        return self._status
