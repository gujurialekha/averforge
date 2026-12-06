# Review schedule

Facts in the blueprint that go out of date fastest, with how often to check them. Values are as of November 2026.

## Regulation (check every quarter)

| Item | Status in November 2026 | Watch for |
|---|---|---|
| GDPR changes in the EU Digital Omnibus | Proposal only. Council position agreed 21 Oct 2026 | Final text, any change to the 72-hour breach window or to the personal-data definition |
| EU–US Data Privacy Framework | Valid. Appeal C-703/25 P pending | The Court of Justice ruling |
| EU Data Act switching charges | Banned from 12 Jan 2027 (law-firm commentary) | Confirm in the Regulation; cloud providers' egress terms |
| EU Cyber Resilience Act | Vulnerability reporting since 11 Sep 2026. Full application 11 Dec 2027 | Harmonised standards and final guidance on remote data processing |
| EU AI Act | Art. 50 transparency since 2 Aug 2026. Prohibition 9 and the end of the marking grace period on 2 Dec 2026. Annex III high-risk rules 2 Dec 2027 | Further amendments and codes of practice |
| European Accessibility Act / EN 301 549 | Official Journal cites V3.2.1 (WCAG 2.1). V4.1.1 (WCAG 2.2) published Sep 2026 | Official Journal citation of V4.1.1 |
| NIS2 | Transposition still late in some member states | Transposition updates |
| India DPDP Rules | Core duties apply about May 2027 | The exact date |
| California CCPA regulations | ADMT rules from 1 Jan 2027. Risk-assessment attestations 1 Apr 2028. Audits 2028–2030 | Enforcement and amendments |
| US state privacy laws | About 24 comprehensive laws | New states and effective dates |
| HIPAA Security Rule | Proposed rule (Jan 2025). Final rule expected around Jul 2027 | Publication of the final rule |
| PCI DSS | v4.0.1 | New versions or SAQ changes |
| CISA BOD 26-04 | Risk-based patch timelines, replacing BOD 22-01 | Changes to the timeline table |

## Standards and specifications (check every six months)

| Item | Status in November 2026 | Watch for |
|---|---|---|
| NIST SP 800-63-4 | Final, Jul 2025 | Errata and supplements |
| OAuth 2.1 | Internet-Draft 17 | Publication as an RFC |
| OAuth for browser-based apps | RFC 10017, Aug 2026 | Errata |
| OWASP Top 10 | 2025 edition | Next edition |
| OWASP ASVS | 5.0.0 | 5.0.1 |
| OWASP API Security Top 10 | 2023 edition | New edition |
| OWASP Top 10 for LLM Applications | 2025 edition | New edition |
| NIST SSDF (SP 800-218) | v1.1 final, revision in draft | Final revision |
| Idempotency-Key header | Internet-Draft 09 | RFC |
| RateLimit headers | Internet-Draft 12 | RFC |
| OpenAPI | 3.2.1 | Next minor or major version |
| WCAG | 2.2. WCAG 3 still a working draft | WCAG 3 Candidate Recommendation |
| Core Web Vitals | LCP, INP, CLS | Metric or threshold changes |
| SLSA | 1.2 | Next version and Source track levels |
| SBOM formats | CycloneDX 1.7 (ECMA-424), SPDX 3.0, CISA 2025 minimum elements in draft | Final CISA guidance |
| OpenTelemetry | Profiles in public alpha. Metrics SDK maturity varies by language | Profiles moving to beta or stable |
| FOCUS (cloud billing data) | 1.4 | 1.5 |

## Versions and licences (check every quarter)

| Item | Status in November 2026 |
|---|---|
| PostgreSQL | 19 released 19 Nov 2026. 18 supported to Nov 2030. 15 end of life Nov 2027 |
| Kubernetes | 1.35 to 1.37 supported. 1.35 end of life Feb 2027 |
| Terraform | Business Source License from v1.6. OpenTofu is the open-source fork |
| Redis, Valkey, Elasticsearch, OpenSearch | Redis offers AGPLv3 from Redis 8. Valkey is BSD. Elastic added AGPL. OpenSearch sits under the Linux Foundation |
| Time zone and locale data | tzdata 2026f, CLDR 49 |
| DORA metrics | Five metrics, including deployment rework rate |

## After any major cloud outage

Read the published postmortem. Note whether it fits the pattern in section 5 of the blueprint, a bad change pushed everywhere at once or a shared dependency failing. If it doesn't fit, record what was different.

## Areas that need stronger sources

These parts of the blueprint lean on standard practice or secondary sources. They are the first to improve:
- SOC 2 observation periods;
- the PCI DSS penetration-testing clause;
- public IPv4 pricing;
- front-end error monitoring;
- key management and envelope encryption;
- OpenID Connect;
- entitlement design;
- bug-bounty norms;
- log-ingestion costs;
- data-residency practice.
