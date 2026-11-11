import re

def mask_imei(imei):
    """
    Removes dashes and whitespace, then hides all but the last four characters.
    Returns an empty string for None, non-string or empty input.
    Inputs of four characters or fewer are fully masked so nothing leaks.
    """
    if not isinstance(imei, str):
        return ""
    imei = "".join(imei.replace('-', '').split())
    if len(imei) <= 4:
        return '*' * len(imei)
    return '*' * (len(imei) - 4) + imei[-4:]

def parse_parts_order(text):
    """
    Parses 'screen x1; battery x2' into a {part: quantity} dictionary.
    Items may be separated by ';' or ','.
    Returns an empty dict for None or non-string input.
    Items that are not written as 'part xQTY' (QTY a positive whole number)
    are skipped. Repeated parts have their quantities added together.
    """
    order = {}
    if not isinstance(text, str):
        return order
    for item in re.split(r'[;,]', text):
        # split on the last 'x' so part names containing 'x' still work
        part, sep, qty = item.rpartition('x')
        part, qty = part.strip(), qty.strip()
        if not sep or not part or not (qty.isascii() and qty.isdigit()):
            continue
        try:
            quantity = int(qty)
        except ValueError:
            # e.g. digit strings longer than Python's int conversion limit
            continue
        if quantity <= 0:
            continue
        order[part] = order.get(part, 0) + quantity
    return order

def parse_model(text):
    """
    Splits 'Brand Model name' into a (brand, model) tuple.
    Returns ('', '') for None, non-string or blank input and
    (brand, '') when only one word is given.
    """
    if not isinstance(text, str):
        return "", ""
    words = text.split(maxsplit=1)
    if not words:
        return "", ""
    if len(words) == 1:
        return words[0].title(), ""
    return words[0].title(), words[1].strip()

def main():
    print("==== Running mask_imei ====")
    value = input("Enter an IMEI number (e.g. 35-209900-176148-1): ")
    print("Masked IMEI:", mask_imei(value))

    print("\n==== Running parse_parts_order ====")
    value = input("Enter parts and quantities as PART xQTY separated by ; (e.g. screen x1; battery x2): ")
    print("Parts order:", parse_parts_order(value))

    print("\n==== Running parse_model ====")
    value = input("Enter the phone brand and model (e.g. Samsung Galaxy S23): ")
    print("Brand and model:", parse_model(value))

if __name__ == "__main__":
    main()
