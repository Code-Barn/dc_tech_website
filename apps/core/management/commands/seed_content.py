from django.core.management.base import BaseCommand

from core.models import CapabilityCard, RemediationLog, VerifiedImpact


DATA = [
    # ── root (default) ──
    {
        "model": CapabilityCard,
        "node_path": "root",
        "items": [
            {
                "title": "Cyber Security & Threat Containment",
                "focus": "Business Email Compromise (BEC) triage, session eviction, and root-level malicious API OAuth de-authorization.",
                "tech_tag": "[ CAPABILITY_01: EMERGENCY_RESPONSE ]",
                "order": 1,
            },
            {
                "title": "Phishing-Resistant Identity Hardening",
                "focus": "Eliminating vulnerable SMS-based vectors domain-wide. Multi-Organizational Unit (OU) deployment, native Apple Passkey implementation, and secure cloud credential vaulting.",
                "tech_tag": "[ CAPABILITY_02: ZERO_TRUST_INFRA ]",
                "order": 2,
            },
            {
                "title": "Secure Application & Network Architecture",
                "focus": "Infrastructure hardening, custom professional web asset development, and building application frameworks with containerized data security baked directly into the root code.",
                "tech_tag": "[ CAPABILITY_03: DEVSECOPS_GOVERNANCE ]",
                "order": 3,
            },
        ],
    },
    {
        "model": VerifiedImpact,
        "node_path": "root",
        "items": [
            {
                "status_tag": "STATUS: MITIGATED",
                "quote": "DC_tech neutralized an active session hijacking attack on our cloud directory within an hour of contact. Absolute precision.",
                "client_info": "Operations Director, Manufacturing Firm",
            },
            {
                "status_tag": "STATUS: HARDENED",
                "quote": "Eliminated our persistent credential-stuffing vulnerability and migrated 40+ endpoints to passkeys seamlessly.",
                "client_info": "Principal Engineer, FinTech Local",
            },
            {
                "status_tag": "STATUS: COMPLIANT",
                "quote": "Bespoke infrastructure overhaul with security baked straight into the source code. Fast, lightweight, and unyielding.",
                "client_info": "Founder, Regional Logistics",
            },
        ],
    },
    {
        "model": RemediationLog,
        "node_path": "root",
        "items": [
            {
                "vector": "Active OAuth Hijacking & Malicious Application Sprawl",
                "remediation": "On-site deployment window completed in 30 minutes. Terminated concurrent malicious session states, wiped local sorting rules, and instituted global root API blocklists to neutralize data center proxy attacks. Perimeter fully held.",
            },
        ],
    },
    # ── legal ──
    {
        "model": CapabilityCard,
        "node_path": "legal",
        "items": [
            {
                "title": "Secure Intake Nodes & Encrypted Custody",
                "focus": "Transitioning from unsecured client portals and raw email intake to sandboxed, cryptographically documented entry arrays.",
                "tech_tag": "[ LEGAL_01: INTAKE_ISOLATION ]",
                "order": 1,
            },
            {
                "title": "Phishing-Resistant Counsel Hardening",
                "focus": "Eradicating legacy SMS vectors across partners and assistants. Native Passkey enforcement and zero-trust credentials orchestration for high-stakes litigation file shares.",
                "tech_tag": "[ LEGAL_02: PERIMETER_ARMOR ]",
                "order": 2,
            },
            {
                "title": "Immutable Litigation Ledgers",
                "focus": "Air-gapped disaster recovery designs isolating local legal endpoint databases from active server configurations, insulating sensitive casework files from ransomware loops.",
                "tech_tag": "[ LEGAL_03: COLD_DATA_VAULT ]",
                "order": 3,
            },
        ],
    },
    {
        "model": RemediationLog,
        "node_path": "legal",
        "items": [
            {
                "vector": "Compromised Office Directory Structure & Data Exfiltration Surface",
                "remediation": "Terminated unauthorized multi-tenant workspace rules routing messaging arrays externally. Wiped stale API tokens leaking corporate context, and stood up specialized isolated counsel instances. Perimeter fully held.",
            },
        ],
    },
    # ── local ──
    {
        "model": CapabilityCard,
        "node_path": "local",
        "items": [
            {
                "title": "Custom Web & Application Design",
                "focus": "Building fast, high-performance web spaces and custom inventory frameworks tailored to grow your local business footprint safely.",
                "tech_tag": "[ SERVICE: WEB_DEVELOPMENT ]",
                "order": 1,
            },
            {
                "title": "Business Infrastructure & IT Consulting",
                "focus": "Full-scale office hardware setups, secure server configurations, multi-device management, and network mapping to streamline your team's workflow.",
                "tech_tag": "[ SERVICE: OFFICE_MANAGEMENT ]",
                "order": 2,
            },
            {
                "title": "Home Network Optimization & Repair Support",
                "focus": "Eliminating dead zones, setting up high-tier home router gear, securing family privacy layers, and troubleshooting smart devices cleanly.",
                "tech_tag": "[ SERVICE: ON_SITE_OPTIMIZATION ]",
                "order": 3,
            },
        ],
    },
    {
        "model": RemediationLog,
        "node_path": "local",
        "items": [
            {
                "vector": "Local Small Business Network Bottlenecks & Legacy Configurations.",
                "remediation": "Overhauled local office routing arrays, re-terminated broken local drops, and structured clean local network segmentation rules. Eliminated dropped processing states completely.",
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Seed the database with initial content for the landing page."

    def handle(self, *args, **options):
        for group in DATA:
            model = group["model"]
            node_path = group["node_path"]
            qs = model.objects.filter(node_path=node_path)
            if qs.exists():
                self.stdout.write(
                    f"Skipping {model.__name__} node_path={node_path!r} — "
                    f"already seeded ({qs.count()} records)"
                )
                continue
            for item in group["items"]:
                model.objects.create(node_path=node_path, **item)
            self.stdout.write(
                self.style.SUCCESS(
                    f"Seeded {len(group['items'])} {model.__name__} record(s) "
                    f"for node_path={node_path!r}"
                )
            )
