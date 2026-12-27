"""Number-system and data-representation helpers (Section 4.3)."""
import ipaddress


def convert_decimal(n):
    """Return the same non-negative integer in binary, octal and hexadecimal."""
    if n < 0:
        raise ValueError("Enter a non-negative whole number.")
    return {"decimal": str(n), "binary": bin(n)[2:], "octal": oct(n)[2:], "hex": hex(n)[2:].upper()}


def ipv4_to_binary(text):
    """'192.168.1.1' -> '11000000.10101000.00000001.00000001' (4 bytes = 32 bits)."""
    try:
        ip = ipaddress.IPv4Address(text.strip())
    except ValueError:
        raise ValueError("Enter a valid IPv4 address such as 192.168.1.1")
    octets = str(ip).split(".")
    return {"ip": str(ip),
            "binary": ".".join(format(int(o), "08b") for o in octets),
            "hex": ".".join(format(int(o), "02X") for o in octets),
            "integer": int(ip)}


def format_size(num_bytes):
    """Bytes -> KB/MB/GB using 1 KB = 1024 bytes."""
    if num_bytes < 0:
        raise ValueError("Size cannot be negative.")
    return {"bytes": num_bytes, "KB": round(num_bytes / 1024, 3),
            "MB": round(num_bytes / 1024 ** 2, 6), "GB": round(num_bytes / 1024 ** 3, 9)}
