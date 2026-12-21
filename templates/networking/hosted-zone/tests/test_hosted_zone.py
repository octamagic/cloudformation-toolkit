"""Assertions for networking/hosted-zone."""

from __future__ import annotations

import re


def test_zone_survives_deletion_and_replacement(template) -> None:
    assert template.deletion_policy("HostedZone") == "Retain", (
        "A new zone gets new name servers. The parent domain keeps delegating to "
        "the old ones, and the subdomain stops resolving with no error anywhere."
    )
    assert template.resources["HostedZone"].get("UpdateReplacePolicy") == "Retain", (
        "Replacement destroys the zone just like deletion does."
    )


def test_zone_name_reaches_the_zone(template) -> None:
    assert template.prop("HostedZone", "Name") == {"Ref": "ZoneName"}


def test_zone_name_must_be_a_bare_fqdn(template) -> None:
    pattern = template.param("ZoneName")["AllowedPattern"]
    assert re.fullmatch(pattern, "accounting.example.com")
    assert re.fullmatch(pattern, "example.co")
    assert not re.fullmatch(pattern, "accounting.example.com."), (
        "A trailing dot produces a record name Route 53 and the parent disagree on."
    )
    assert not re.fullmatch(pattern, "accounting"), "a bare label is not a zone"
    assert not re.fullmatch(pattern, "Accounting.Example.com"), "keep names lowercase"


def test_outputs_carry_what_delegation_needs(template) -> None:
    for name in ("HostedZoneId", "ZoneName", "NameServers"):
        assert name in template.outputs, (
            f"{name} is what a caller needs to delegate the zone and wire other templates to it."
        )
