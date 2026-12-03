
from unittest.mock import Mock

import dns.exception
import dns.resolver
import pytest

from email_intelligence.dns_resolver import DNSResolver


@pytest.fixture
def dns_client():
    client = DNSResolver()
    client.resolver = Mock()
    return client


def test_resolve_a_record(dns_client):
    dns_client.resolver.resolve.return_value = [
        Mock(address="93.184.216.34")
    ]

    result = dns_client.resolve("example.com", "A")

    assert result.status == "success"
    assert result.domain == "example.com"
    assert result.record_type == "A"
    assert result.records == [
        {"address": "93.184.216.34"}
    ]


def test_resolve_aaaa_record(dns_client):
    dns_client.resolver.resolve.return_value = [
        Mock(address="2606:2800:220:1:248:1893:25c8:1946")
    ]

    result = dns_client.resolve("example.com", "AAAA")

    assert result.status == "success"
    assert len(result.records) == 1
    assert "address" in result.records[0]


def test_resolve_mx_record(dns_client):
    dns_client.resolver.resolve.return_value = [
        Mock(
            preference=10,
            exchange="mail.example.com."
        )
    ]

    result = dns_client.resolve("example.com", "MX")

    assert result.status == "success"
    assert result.records == [
        {
            "priority": 10,
            "exchange": "mail.example.com"
        }
    ]


def test_domain_does_not_exist(dns_client):
    dns_client.resolver.resolve.side_effect = (
        dns.resolver.NXDOMAIN()
    )

    result = dns_client.resolve("invalid.example", "MX")

    assert result.status == "nxdomain"
    assert result.records == []
    assert result.error is not None


def test_no_mx_record(dns_client):
    dns_client.resolver.resolve.side_effect = (
        dns.resolver.NoAnswer()
    )

    result = dns_client.resolve("example.com", "MX")

    assert result.status == "no_record"
    assert result.records == []


def test_dns_timeout(dns_client):
    dns_client.resolver.resolve.side_effect = (
        dns.exception.Timeout()
    )

    result = dns_client.resolve("example.com", "MX")

    assert result.status == "timeout"
    assert result.records == []


def test_no_nameservers(dns_client):
    dns_client.resolver.resolve.side_effect = (
        dns.resolver.NoNameservers()
    )

    result = dns_client.resolve("example.com", "MX")

    assert result.status == "dns_error"


def test_unsupported_record_type(dns_client):
    with pytest.raises(ValueError):
        dns_client.resolve("example.com", "TXT")


def test_resolver_receives_timeout(dns_client):
    dns_client.resolver.resolve.return_value = [
        Mock(address="93.184.216.34")
    ]

    dns_client.resolve("example.com", "A")

    dns_client.resolver.resolve.assert_called_once_with(
        "example.com",
        "A",
        lifetime=3.0
    )
