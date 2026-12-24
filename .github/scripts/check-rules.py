#!/usr/bin/env python3
"""校验 rule/*.list 的格式、重复项与域名后缀重叠。"""

from __future__ import annotations

import glob
import sys

ALLOWED_TYPES = {
    "DOMAIN",
    "DOMAIN-SUFFIX",
    "DOMAIN-KEYWORD",
    "DOMAIN-WILDCARD",
    "IP-CIDR",
    "IP-CIDR6",
    "IP-ASN",
    "URL-REGEX",
    "USER-AGENT",
}


def main() -> int:
    errors: list[str] = []
    seen_global: dict[str, str] = {}
    domain_entries: list[tuple[str, int, str, str]] = []

    files = sorted(glob.glob("rule/*.list"))
    if not files:
        print("未找到 rule/*.list 文件", file=sys.stderr)
        return 1

    for path in files:
        with open(path, "rb") as fb:
            raw_bytes = fb.read()
        if b"\r\n" in raw_bytes:
            errors.append(f"{path}: 含 CRLF 换行符")

        text = raw_bytes.decode("utf-8")
        if text and not text.endswith("\n"):
            errors.append(f"{path}: 文件末尾缺少换行符")

        for lineno, line in enumerate(text.splitlines(), start=1):
            if line != line.rstrip():
                errors.append(f"{path}:{lineno}: 存在行尾空白")
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue

            parts = [p.strip() for p in stripped.split(",")]
            if len(parts) < 2 or not parts[1]:
                errors.append(f"{path}:{lineno}: 规则格式非法: {line}")
                continue

            rule_type, value = parts[0], parts[1]
            if rule_type not in ALLOWED_TYPES:
                errors.append(f"{path}:{lineno}: 不支持的规则类型 {rule_type!r}")
                continue

            canonical = ",".join(parts)
            if canonical in seen_global:
                errors.append(f"{path}:{lineno}: 与 {seen_global[canonical]} 重复: {canonical}")
            else:
                seen_global[canonical] = f"{path}:{lineno}"

            if rule_type in {"DOMAIN", "DOMAIN-SUFFIX"}:
                domain_entries.append((path, lineno, rule_type, value.lower()))

    for i, (p1, l1, t1, v1) in enumerate(domain_entries):
        for p2, l2, t2, v2 in domain_entries[i + 1 :]:
            if t1 == "DOMAIN-SUFFIX" and (v2 == v1 or v2.endswith("." + v1)):
                errors.append(f"域名重叠: {p1}:{l1} ({t1},{v1}) 覆盖 {p2}:{l2} ({t2},{v2})")
            elif t2 == "DOMAIN-SUFFIX" and (v1 == v2 or v1.endswith("." + v2)):
                errors.append(f"域名重叠: {p2}:{l2} ({t2},{v2}) 覆盖 {p1}:{l1} ({t1},{v1})")

    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1

    print(f"规则校验通过：{len(files)} 个文件，{len(seen_global)} 条规则")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
