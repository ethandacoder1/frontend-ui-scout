#!/usr/bin/env python3
"""Integrity checks for the UI Scout Agent Skill package.

The skill itself has no runtime dependencies. This validator is a
development tool and uses PyYAML (see requirements-dev.txt) so the
SKILL.md frontmatter is parsed with a real YAML parser, including
duplicate-key detection, instead of a regex approximation.

It validates local packaging, metadata, and catalog completeness only.
It does not access the internet or make claims about actual site
availability, pricing, or licensing.
"""
from __future__ import annotations

import ipaddress
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

try:
    import yaml
except ImportError:  # pragma: no cover - exercised only without dev deps
    yaml = None

ROOT = Path(__file__).resolve().parent.parent
SKILL_DIRNAME = "frontend-ui-scout"
DIRECTORIES = [
    "01-component-marketplaces.md", "02-application-ui.md",
    "03-design-inspiration.md", "04-css-and-generators.md",
    "05-motion-and-3d.md", "06-templates-and-builders.md",
    "07-discovery-index.md",
]
EXPECTED_COUNTS = (14, 12, 14, 8, 5, 7, 1)

_HOST_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]*[a-z0-9])?\Z")


def _construct_unique_mapping(loader, node, deep=False):
    """YAML mapping constructor that rejects duplicate keys.

    PyYAML's default constructor silently keeps the last value when a
    mapping repeats a key, which would let a duplicated ``name:`` or
    ``description:`` in the frontmatter pass unnoticed.
    """
    loader.flatten_mapping(node)
    mapping = {}
    for key_node, value_node in node.value:
        key = loader.construct_object(key_node, deep=deep)
        try:
            duplicate = key in mapping
        except TypeError:
            raise yaml.YAMLError(f"unhashable frontmatter key: {key!r}")
        if duplicate:
            raise yaml.YAMLError(f"duplicate key in frontmatter: {key!r}")
        mapping[key] = loader.construct_object(value_node, deep=deep)
    return mapping


if yaml is not None:
    class _UniqueKeyLoader(yaml.SafeLoader):
        """SafeLoader variant that fails on duplicate mapping keys."""

    _UniqueKeyLoader.add_constructor(
        yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,
        _construct_unique_mapping,
    )


def parse_frontmatter(text):
    """Return (fields, errors) for the YAML frontmatter of SKILL.md."""
    match = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", text, re.S)
    if not match:
        return None, ["SKILL.md must start with YAML frontmatter"]
    if yaml is None:
        return None, [
            "PyYAML is required to validate the frontmatter; "
            "install the development dependencies with "
            "`python -m pip install -r requirements-dev.txt`"
        ]
    try:
        fields = yaml.load(match.group(1), Loader=_UniqueKeyLoader)
    except yaml.YAMLError as exc:
        detail = " ".join(str(exc).split())
        return None, [f"Invalid YAML frontmatter: {detail}"]
    if not isinstance(fields, dict):
        return None, ["SKILL.md frontmatter must be a YAML mapping"]
    return fields, []


def _check_frontmatter_fields(fields, skill_dirname):
    errors = []
    for key in fields:
        if not isinstance(key, str):
            errors.append(f"Frontmatter keys must be strings, got {key!r}")

    name = fields.get("name")
    if name is None:
        errors.append("Frontmatter is missing required field: name")
    elif not isinstance(name, str) or not name.strip():
        errors.append("Frontmatter field 'name' must be a non-empty string")
    else:
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64:
            errors.append(f"Invalid skill name: {name!r}")
        if name != skill_dirname:
            errors.append(
                f"name field ({name!r}) must match skill directory "
                f"({skill_dirname!r})"
            )

    description = fields.get("description")
    if description is None:
        errors.append("Frontmatter is missing required field: description")
    elif not isinstance(description, str) or not description.strip():
        errors.append(
            "Frontmatter field 'description' must be a non-empty string"
        )
    elif not 1 <= len(description) <= 1024:
        errors.append("description must be 1-1024 characters")

    compatibility = fields.get("compatibility")
    if compatibility is not None:
        if not isinstance(compatibility, str):
            errors.append("Frontmatter field 'compatibility' must be a string")
        elif len(compatibility) > 500:
            errors.append("compatibility must be <=500 characters")

    license_value = fields.get("license")
    if license_value is not None and not isinstance(license_value, str):
        errors.append("Frontmatter field 'license' must be a string")

    return errors


def validate_url(url):
    """Return an error for a malformed HTTPS URL; no DNS or network checks."""
    if not isinstance(url, str) or not url:
        return f"Invalid URL: {url!r}"
    if any(ord(ch) <= 0x20 or ord(ch) == 0x7F for ch in url) or "\\" in url:
        return f"Invalid URL (whitespace, control, or backslash): {url!r}"
    try:
        parts = urlsplit(url)
    except ValueError as exc:
        return f"Invalid URL: {url!r} ({exc})"
    if parts.scheme != "https":
        return f"URL must use https: {url!r}"
    if parts.username is not None or parts.password is not None:
        return f"URL must not contain credentials: {url!r}"
    hostname = parts.hostname
    if not hostname:
        return f"URL must contain a hostname: {url!r}"
    try:
        ipaddress.ip_address(hostname)
        is_ip = True
    except ValueError:
        is_ip = False
    if not is_ip:
        labels = hostname.rstrip(".").split(".")
        if len(labels) < 2 or any(
            not _HOST_LABEL.fullmatch(label) for label in labels
        ):
            return f"URL hostname is malformed: {url!r}"
    try:
        port = parts.port
    except ValueError:
        return f"URL port is malformed or out of range: {url!r}"
    if port is not None and not 1 <= port <= 65535:
        return f"URL port is out of range: {url!r}"
    return None


def normalize_url(url):
    """Conservative duplicate key: host case, default port, empty root path.

    Preserve path spelling, trailing slashes outside the root, query order,
    fragments, and even empty query/fragment delimiters. No equivalence is
    assumed for resources that a server or browser might distinguish.
    """
    parts = urlsplit(url)
    hostname = parts.hostname.lower()
    if ":" in hostname:
        hostname = f"[{hostname}]"
    netloc = hostname
    if parts.port is not None and parts.port != 443:
        netloc += f":{parts.port}"
    # Keep the original suffix rather than urlunsplit, which drops empty
    # query/fragment delimiters. urlsplit already provides the path.
    tail = url[len(parts.scheme) + 3 + len(parts.netloc):]
    if not parts.path:
        tail = "/" + tail
    return "https://" + netloc + tail


def extract_catalog_urls(content):
    """Resource-name links from a directory table (first column)."""
    return re.findall(r"^\| \[[^]]+\]\((\S+)\) \|", content, re.M)


def validate_skill(root=ROOT, expected_counts=EXPECTED_COUNTS):
    """Validate the skill package under root; return a list of errors."""
    root = Path(root)
    skill = root / "skills" / SKILL_DIRNAME
    references = skill / "references"
    errors = []

    skill_md = skill / "SKILL.md"
    if not skill_md.is_file():
        return [f"SKILL.md is missing: {skill_md}"]
    text = skill_md.read_text(encoding="utf-8")

    fields, frontmatter_errors = parse_frontmatter(text)
    errors.extend(frontmatter_errors)
    if fields is not None:
        errors.extend(_check_frontmatter_fields(fields, skill.name))

    if len(text.splitlines()) >= 500:
        errors.append("SKILL.md should be shorter than 500 lines")

    # All markdown links into references from SKILL.md should resolve.
    for target in re.findall(r"\]\((references/[^)#]+)(?:#[^)]+)?\)", text):
        if not (skill / target).is_file():
            errors.append(f"Unresolved reference: {target}")

    catalog = []
    for filename, expected in zip(DIRECTORIES, expected_counts):
        path = references / filename
        if not path.is_file():
            errors.append(f"Missing directory file: {filename}")
            continue
        content = path.read_text(encoding="utf-8")
        urls = extract_catalog_urls(content)
        if len(urls) != expected:
            errors.append(
                f"{filename}: expected {expected} links, got {len(urls)}"
            )
        catalog.extend(urls)
        if b"\r\n" in path.read_bytes():
            errors.append(f"Windows newlines in {filename}")

    expected_total = sum(expected_counts)
    if len(catalog) != expected_total:
        errors.append(f"Expected {expected_total} links, found {len(catalog)}")

    for url in catalog:
        problem = validate_url(url)
        if problem:
            errors.append(problem)

    seen = {}
    for url in catalog:
        if validate_url(url):
            continue
        normalized = normalize_url(url)
        if normalized in seen:
            errors.append(
                f"Duplicate catalog URL: {url!r} duplicates "
                f"{seen[normalized]!r} (normalized: {normalized})"
            )
        else:
            seen[normalized] = url

    return errors


def catalog_count(root=ROOT):
    references = Path(root) / "skills" / SKILL_DIRNAME / "references"
    total = 0
    for filename in DIRECTORIES:
        path = references / filename
        if path.is_file():
            total += len(extract_catalog_urls(path.read_text(encoding="utf-8")))
    return total


def main(argv=None):
    errors = validate_skill(ROOT)
    if errors:
        for err in errors:
            print(f"FAIL: {err}", file=sys.stderr)
        return 1
    print(
        "PASS: Agent Skill frontmatter, reference links, and "
        f"{catalog_count(ROOT)} unique resource URLs verified."
    )
    print(
        "Note: Local validation only; live links, licenses and "
        "accessibility are not tested."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
