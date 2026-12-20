import os
from dataclasses import dataclass
from urllib.parse import urlencode


def _text(name, default):
    return os.environ.get(name, default)


def _number(name, default):
    return int(os.environ.get(name, str(default)))


def _flag(name, default):
    return os.environ.get(name, default).strip().lower() in ("1", "true", "yes", "on")


@dataclass(frozen=True)
class Settings:
    base_url: str
    admin_path: str
    admin_user: str
    admin_password: str
    language: str
    headless: bool
    slow_mo: int
    timeout_ms: int
    http_timeout: float
    reset_command: str
    artifacts_dir: str
    product_id: int
    product_name: str
    search_term: str
    second_product_id: int
    second_product_name: str
    option_product_id: int
    min_qty_product_id: int
    out_of_stock_product_id: int
    coupon_valid: str
    coupon_expired: str

    def store_url(self, route, **params):
        query = {"route": route, "language": self.language}
        query.update(params)
        return f"{self.base_url}/index.php?{urlencode(query, safe='/')}"

    def admin_url(self, route, token, **params):
        query = {"route": route, "user_token": token}
        query.update(params)
        return f"{self.base_url}{self.admin_path}index.php?{urlencode(query, safe='/')}"

    def admin_login_url(self):
        return f"{self.base_url}{self.admin_path}"


def load_settings():
    admin_path = "/" + _text("OC_ADMIN_PATH", "/admin/").strip("/") + "/"
    return Settings(
        base_url=_text("OC_BASE_URL", "http://localhost:8080").rstrip("/"),
        admin_path=admin_path,
        admin_user=_text("OC_ADMIN_USER", "admin"),
        admin_password=_text("OC_ADMIN_PASSWORD", "admin123"),
        language=_text("OC_LANGUAGE", "en-gb"),
        headless=_flag("HEADLESS", "true"),
        slow_mo=_number("SLOW_MO_MS", 0),
        timeout_ms=_number("OC_TIMEOUT_MS", 15000),
        http_timeout=float(_text("OC_HTTP_TIMEOUT", "20")),
        reset_command=_text("OC_RESET_COMMAND", ""),
        artifacts_dir=_text("ARTIFACTS_DIR", "artifacts"),
        product_id=_number("OC_PRODUCT_ID", 40),
        product_name=_text("OC_PRODUCT_NAME", "iPhone"),
        search_term=_text("OC_SEARCH_TERM", "iphone"),
        second_product_id=_number("OC_SECOND_PRODUCT_ID", 43),
        second_product_name=_text("OC_SECOND_PRODUCT_NAME", "MacBook"),
        option_product_id=_number("OC_OPTION_PRODUCT_ID", 30),
        min_qty_product_id=_number("OC_MIN_QTY_PRODUCT_ID", 0),
        out_of_stock_product_id=_number("OC_OUT_OF_STOCK_PRODUCT_ID", 0),
        coupon_valid=_text("OC_COUPON_VALID", ""),
        coupon_expired=_text("OC_COUPON_EXPIRED", ""),
    )
