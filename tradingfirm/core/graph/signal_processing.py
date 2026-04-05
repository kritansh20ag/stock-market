"""Signal processing — parse final trade decision text into structured output."""

import re


class SignalProcessor:
    """Extracts a structured trading signal from the portfolio manager's text output."""

    def __init__(self, llm=None):
        self.llm = llm

    def process_signal(self, full_signal: str) -> dict:
        """Parse the final trade decision text into a structured dict.

        Attempts regex extraction first, falls back to LLM parsing if available.
        """
        if not full_signal:
            return {"action": "SKIP", "confidence": 0, "raw": ""}

        result = {
            "action": self._extract_action(full_signal),
            "rating": self._extract_field(full_signal, r"RATING:\s*(.+?)(?:\n|$)"),
            "entry": self._extract_price(full_signal, r"Entry.*?:\s*[\$₹]?([\d,.]+)"),
            "stop_loss": self._extract_price(full_signal, r"Stop Loss.*?:\s*[\$₹]?([\d,.]+)"),
            "target_1": self._extract_price(full_signal, r"Target 1.*?:\s*[\$₹]?([\d,.]+)"),
            "target_2": self._extract_price(full_signal, r"Target 2.*?:\s*[\$₹]?([\d,.]+)"),
            "confidence": self._extract_number(full_signal, r"Confidence:\s*(\d+)"),
            "hold_period": self._extract_field(full_signal, r"Hold Period.*?:\s*(.+?)(?:\n|$)"),
            "risk_reward": self._extract_field(full_signal, r"Risk.?Reward.*?:\s*(.+?)(?:\n|$)"),
            "raw": full_signal,
        }

        return result

    def _extract_action(self, text: str) -> str:
        """Extract BUY/SELL/HOLD/SKIP action from text."""
        text_upper = text.upper()

        # Look for explicit markers
        for pattern in [
            r"FINAL TRANSACTION PROPOSAL:\s*\*?\*?(BUY|SELL|HOLD|SKIP)",
            r"Action:\s*\*?\*?(BUY|SELL|HOLD|SKIP)",
            r"RATING:\s*(Buy|Sell|Hold|Overweight|Underweight)",
        ]:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                action = match.group(1).upper()
                if action in ("OVERWEIGHT",):
                    return "BUY"
                if action in ("UNDERWEIGHT",):
                    return "SELL"
                return action

        # Fallback: count occurrences
        buy_count = len(re.findall(r"\bBUY\b", text_upper))
        sell_count = len(re.findall(r"\bSELL\b", text_upper))
        hold_count = len(re.findall(r"\bHOLD\b", text_upper))

        counts = {"BUY": buy_count, "SELL": sell_count, "HOLD": hold_count}
        if max(counts.values()) > 0:
            return max(counts, key=counts.get)

        return "SKIP"

    def _extract_price(self, text: str, pattern: str) -> float | None:
        """Extract a price value from text."""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(",", ""))
            except ValueError:
                return None
        return None

    def _extract_number(self, text: str, pattern: str) -> int | None:
        """Extract an integer from text."""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return int(match.group(1))
            except ValueError:
                return None
        return None

    def _extract_field(self, text: str, pattern: str) -> str | None:
        """Extract a text field from text."""
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(1).strip()
        return None
