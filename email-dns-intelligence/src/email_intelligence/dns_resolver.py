
from dataclasses import dataclass, field

import dns.exception
import dns.resolver


@dataclass
class DNSResult:
    domain: str
    record_type: str
    status: str
    records: list[dict] = field(default_factory=list)
    error: str | None = None


class DNSResolver:
    SUPPORTED_RECORDS = {"A", "AAAA", "MX"}

    def __init__(self, timeout: float = 3.0):
        self.timeout = timeout
        self.resolver = dns.resolver.Resolver()

    def resolve(self, domain: str, record_type: str) -> DNSResult:
        record_type = record_type.upper()

        if record_type not in self.SUPPORTED_RECORDS:
            raise ValueError(
                f"Tipo di record non supportato: {record_type}"
            )

        try:
            answers = self.resolver.resolve(
                domain,
                record_type,
                lifetime=self.timeout
            )

            records = []

            for answer in answers:
                if record_type == "MX":
                    records.append({
                        "priority": answer.preference,
                        "exchange": str(answer.exchange).rstrip(".")
                    })

                elif record_type in {"A", "AAAA"}:
                    records.append({
                        "address": answer.address
                    })

            return DNSResult(
                domain=domain,
                record_type=record_type,
                status="success",
                records=records
            )

        except dns.resolver.NXDOMAIN:
            return DNSResult(
                domain=domain,
                record_type=record_type,
                status="nxdomain",
                error="Il dominio non esiste"
            )

        except dns.resolver.NoAnswer:
            return DNSResult(
                domain=domain,
                record_type=record_type,
                status="no_record",
                error=f"Nessun record {record_type} disponibile"
            )

        except dns.exception.Timeout:
            return DNSResult(
                domain=domain,
                record_type=record_type,
                status="timeout",
                error="Timeout durante la richiesta DNS"
            )

        except dns.resolver.NoNameservers:
            return DNSResult(
                domain=domain,
                record_type=record_type,
                status="dns_error",
                error="Nessun nameserver utilizzabile"
            )
