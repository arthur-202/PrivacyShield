"""Sanitização local de chamados de suporte em português."""

import re


SENSITIVE_DATA = re.compile(
    r"(?P<EMAIL>[\w.!#$%&'*+/=?^`{|}~-]+@[\w-]+(?:\.[\w-]+)+)"
    r"|(?P<CPF>(?<!\w)(?:[0-9]{3}\.[0-9]{3}\.[0-9]{3}-[0-9]{2}|[0-9]{11})(?!\w))"
    r"|(?P<TELEFONE>(?<!\w)(?:\+55[ \t]*)?"
    r"(?:\([0-9]{2}\)[ \t]*|[0-9]{2}[ \t]+)"
    r"[0-9]{4,5}[- ][0-9]{4}(?!\w))"
)


def _valid_cpf(digits: str) -> bool:
    if len(set(digits)) == 1:
        return False

    for length in (9, 10):
        total = sum(int(digit) * weight for digit, weight in zip(
            digits[:length], range(length + 1, 1, -1)
        ))
        if int(digits[length]) != (total * 10 % 11) % 10:
            return False
    return True


def sanitize(text: str) -> str:
    """Substitui dados reconhecidos por marcadores estáveis dentro do texto."""
    markers: dict[str, dict[str, str]] = {}

    def replace(match: re.Match[str]) -> str:
        kind = match.lastgroup
        value = match[0]
        if kind == "EMAIL":
            key = value
        else:
            key = re.sub(r"[^0-9]", "", value)
            if kind == "CPF" and len(value) == 11 and not _valid_cpf(key):
                return value
            if kind == "TELEFONE" and value.startswith("+55"):
                key = key[2:]

        values = markers.setdefault(kind, {})
        if key not in values:
            values[key] = f"[{kind}_{len(values) + 1}]"
        return values[key]

    return SENSITIVE_DATA.sub(replace, text)


if __name__ == "__main__":
    ticket = (
        "Meu CPF é 000.000.000-00. O pedido 123456 foi cobrado duas vezes. "
        "Podem responder em cliente@example.com ou ligar para (00) 90000-0000? "
        "Confirmo que o e-mail correto é cliente@example.com."
    )
    print("Chamado fictício")
    print(ticket)
    print("\nChamado sanitizado")
    print(sanitize(ticket))
