"""Làm sạch văn bản. Dùng CHUNG cho lúc huấn luyện và lúc người dùng tìm kiếm."""
import re

EMAIL = re.compile(r"\S+@\S+")
URL = re.compile(r"(?:https?://|ftp://|www\.)\S+")
PHONE = re.compile(r"\+?\(?\d{3}\)?[-.\s]\d{3}[-.\s]?\d{4}")
LONG_TOKEN = re.compile(r"\S{30,}")        # khối mã uuencode, chuỗi rác
NON_LETTER = re.compile(r"[^a-z]+")


def clean_text(text):
    """Chữ thường, bỏ email/URL/chuỗi rác, chỉ giữ chữ cái."""
    text = str(text).lower()
    for pattern in (EMAIL, URL, LONG_TOKEN):
        text = pattern.sub(" ", text)
    return NON_LETTER.sub(" ", text).strip()


def display_text(text):
    """Văn bản để hiển thị: che email, số điện thoại, gộp khoảng trắng."""
    text = EMAIL.sub("[email]", str(text))
    text = PHONE.sub("[phone]", text)
    text = LONG_TOKEN.sub(" ", text)
    return " ".join(text.split())
