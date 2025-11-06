import re
import html


SCRIPT_TAG_PATTERN = re.compile(r"<script[\s\S]*?>[\s\S]*?<\/script>", re.IGNORECASE)
EMAIL_PATTERN = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
# Keep angle brackets so we can escape them on output. Remove other risky chars.
UNSAFE_CHARS_PATTERN = re.compile(r"[\"'`;(){}|]")


def sanitize_input(input_str: str) -> str:
    if input_str is None:
        return ""
    # Preserve angle brackets; rely on escape_html on output to prevent XSS.
    sanitized = UNSAFE_CHARS_PATTERN.sub("", input_str)
    return sanitized.strip()


def is_valid_email(email: str) -> bool:
    if not email or len(email) > 254:
        return False
    return EMAIL_PATTERN.match(email) is not None


def escape_html(output_str: str) -> str:
    if output_str is None:
        return ""
    return html.escape(output_str, quote=True)


