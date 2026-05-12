import re
import unicodedata

# AI PLACEHOLDER for split by any sort of slash
REGEX_PATH_SEPERATION = re.compile(r"[\\/]+")

# AI PLACEHOLDER for split by any common seperator
REGEX_INNER_SEPERATION = re.compile(r"[._\-\s+@]+")


def normalize(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).casefold()
    return s


def split_camel_and_digits(token: str) -> list[str]:
    # Inserts spaces at camelCase and letter<->digit boundaries
    token = re.sub(r"([a-z])([A-Z])", r"\1 \2", token)
    token = re.sub(r"([A-Za-z])(\d)", r"\1 \2", token)
    token = re.sub(r"(\d)([A-Za-z])", r"\1 \2", token)
    return token.split()


def tokenize_component(comp: str) -> set[str]:
    """
    This is an AI generated placeholder for proper separating.
    """
    parts = [part for part in REGEX_INNER_SEPERATION.split(comp) if part]
    output = set()
    for part in parts:
        output.add(part)
        for w in split_camel_and_digits(part):
            output.add(w)
    return output


def char_ngrams(token: str, n=3) -> set[str]:
    # Add explicit start and end markers
    token = f"^{token}$"
    return (
        {
            token[i : i + n] for i in range(len(token) - n + 1)
        }  # generate substrings of length n
        if len(token) >= n
        else {token}
    )


def tokenize_path(path: str, kgram=3) -> set[str]:
    tokens = set()

    # normalize with unicode NFKC + casefold
    path_normalized = unicodedata.normalize("NFKC", path).casefold()
    tokens.add(path_normalized)

    # a series of sensible splits (to be revisited)
    components = [
        component
        for component in REGEX_PATH_SEPERATION.split(path_normalized)
        if component
    ]

    for component in components:
        tokens |= tokenize_component(component)  # AI placeholder function

    # add extension token
    last = components[-1] if components else ""
    if "." in last:
        ext = last.rsplit(".", 1)[-1]
        tokens.add(f"ext:{ext}")

    # grams for tolerance to typos and partial terms
    grams = set()
    for token in list(tokens):
        if len(token) >= 4 and not token.startswith("ext:") and "/" not in token:
            grams |= {f"gram:{g}" for g in char_ngrams(token, kgram)}

    return tokens | grams
