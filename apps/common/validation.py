import re
from django.core.exceptions import ValidationError


def normalize_phone(value):
    if not isinstance(value, str):
        raise ValidationError("전화번호는 문자열로 입력해 주세요.")
    normalized = re.sub(r"[\s-]", "", value)
    if not re.fullmatch(r"010[0-9]{8}", normalized):
        raise ValidationError("010으로 시작하는 11자리 전화번호를 입력해 주세요.")
    return normalized


NEW_CUSTOMER_PHONE_ERROR = "연락처는 앞 2~3자리, 가운데 3~4자리, 끝 4자리로 입력해 주세요."


def normalize_new_customer_phone(value):
    if isinstance(value, str):
        compact = re.sub(r"\s+", "", value)
        if re.fullmatch(r"[0-9]{9,11}|[0-9]{2,3}-[0-9]{3,4}-[0-9]{4}", compact):
            return compact.replace("-", "")
    raise ValidationError(NEW_CUSTOMER_PHONE_ERROR)


def site_name_key(value):
    return "".join(value.split()).lower()
