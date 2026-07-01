import argparse
from pathlib import Path
from datetime import date
try:
    from PyPDF2 import PdfReader
except Exception:
    PdfReader = None

from okf_utils import make_markdown, write_md, build_catalog


def extract_pdf_text(pdf_path: Path) -> str:
    if PdfReader is None:
        return ""
    reader = PdfReader(str(pdf_path))
    pages = []
    for i, page in enumerate(reader.pages, start=1):
        try:
            text = page.extract_text() or ""
        except Exception:
            text = ""
        pages.append(f"\n\n<!-- page: {i} -->\n" + text)
    return "\n".join(pages)


def first_non_empty_lines(text, limit=12):
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return "\n".join(lines[:limit])


def create_source_docs(input_dir: Path, output_dir: Path):
    source_map = {}
    for pdf in sorted(input_dir.glob("*.pdf")):
        text = extract_pdf_text(pdf)
        title = pdf.stem.replace("_", " ").replace("-", " ").title()
        source_file = output_dir / "sources" / f"{pdf.stem}.md"
        body = f"# Source: {pdf.name}\n\n## Extract Preview\n\n{first_non_empty_lines(text, 80)}\n"
        md = make_markdown(
            type_="source",
            title=title,
            description=f"Extracted source notes from {pdf.name}",
            resource=f"input_pdfs/{pdf.name}",
            tags=["mcp", "pdf-source"],
            body=body,
            timestamp=date.today().isoformat(),
        )
        write_md(source_file, md)
        source_map[pdf.name] = source_file.relative_to(output_dir).as_posix()
    return source_map


def create_curated_concepts(output_dir: Path):
    today = date.today().isoformat()
    concepts = [
        ("concepts/mcp-overview.md", "concept", "Model Context Protocol Overview",
         "MCP enables standardized communication between AI agents, tools, services, and external resources.",
         "sources/WJARR-2025-1401.md", ["mcp", "interoperability", "agentic-ai"],
         """# Model Context Protocol Overview

MCP is used as a standardized integration layer for AI systems that need access to external tools, data, APIs, repositories, websites, and enterprise services.

## Key points

- MCP helps agents move beyond static model knowledge by connecting to live capabilities.
- MCP servers package tools so agents can discover and invoke them consistently.
- MCP improves interoperability, but production use requires governance, secure hosting, and strong tool design.

## Related concepts

- [MCP Security Risks](../risks/mcp-security-risks.md)
- [MCP Tool Design Strategy](../strategies/mcp-tool-design-strategy.md)
- [MCP Hosting Strategy](../strategies/mcp-hosting-strategy.md)
"""),
        ("risks/mcp-security-risks.md", "risk", "MCP Security Risks",
         "Security risks include weak access control, insecure serialization, session misuse, poor approvals, weak logging, and tool poisoning.",
         "sources/CSI_MCP_SECURITY.md", ["mcp", "security", "risk", "prompt-injection"],
         """# MCP Security Risks

MCP deployments can introduce new attack surfaces because agents may dynamically invoke tools and pass context across components.

## Common risks

- Missing or weak authentication and authorization
- Insecure context or data serialization
- Poor approval workflows for sensitive actions
- Token/session replay or improper token lifecycle handling
- Misconfigured tools and excessive permissions
- Poor audit logging and limited incident traceability
- Denial-of-service through malformed or recursive tool requests
- Tool poisoning and downstream prompt-injection risks

## Recommended controls

- Validate parameters against strict schemas
- Sandbox tool execution
- Separate read and write permissions
- Sign and verify sensitive messages
- Filter outputs before downstream use
- Log tool calls, parameters, identities, and result hashes

## Related concepts

- [MCP Governance Strategy](../strategies/mcp-governance-strategy.md)
- [MCP Tool Design Strategy](../strategies/mcp-tool-design-strategy.md)
"""),
        ("strategies/mcp-tool-design-strategy.md", "strategy", "MCP Tool Design Strategy",
         "Design MCP tools around user workflows with clear schemas, balanced granularity, and deterministic execution.",
         "sources/mcp-strategies.md", ["mcp", "tool-design", "schemas", "workflow"],
         """# MCP Tool Design Strategy

Tool design controls how accurately an agent can select and use capabilities.

## Design principles

- Prefer workflow-oriented tools when multiple API calls commonly happen together.
- Avoid tools that are too broad or have too many parameters.
- Keep tool parameters to a manageable number, with sensible defaults.
- Separate read operations from write operations.
- Provide explicit input/output schemas with descriptions and examples.
- Use namespaces such as `domain_noun_verb` to avoid collisions.

## Example naming pattern

```text
github_issue_create
github_issue_list
github_pullrequest_merge
security_vulnerability_scan
knowledge_okf_search
```

## Related concepts

- [MCP Governance Strategy](mcp-governance-strategy.md)
- [MCP Security Risks](../risks/mcp-security-risks.md)
"""),
        ("strategies/mcp-hosting-strategy.md", "strategy", "MCP Hosting Strategy",
         "MCP servers can be hosted locally, remotely, or behind a gateway depending on governance and operational requirements.",
         "sources/mcp-strategies.md", ["mcp", "hosting", "gateway", "architecture"],
         """# MCP Hosting Strategy

MCP server hosting determines how agents access tools and how organizations control updates, authentication, authorization, and observability.

## Hosting options

1. **Local hosting**: fast local iteration, but harder lifecycle and governance control.
2. **Remote hosting**: centralized access and versioning, but requires strong authentication and multi-tenant planning.
3. **MCP gateway**: single endpoint for routing, discovery, policy enforcement, and tool filtering.

## Recommended approach

- Start locally for experimentation.
- Move shared enterprise capabilities to remote MCP servers.
- Use a gateway when many agents and MCP servers need centralized governance.

## Related concepts

- [MCP Governance Strategy](mcp-governance-strategy.md)
- [MCP Tool Design Strategy](mcp-tool-design-strategy.md)
"""),
        ("strategies/mcp-governance-strategy.md", "strategy", "MCP Governance Strategy",
         "Governance covers token isolation, authorization, rate limiting, operational metrics, and lifecycle control.",
         "sources/mcp-strategies.md", ["mcp", "governance", "authorization", "observability"],
         """# MCP Governance Strategy

MCP governance makes agent tool usage auditable, controlled, and scalable.

## Governance controls

- Use token isolation and do not pass caller bearer tokens downstream.
- Choose machine-to-machine or user-delegated authorization per tool.
- Apply per-user, per-tool, and server-level rate limits.
- Monitor token usage, tool-selection accuracy, tool latency, and success rates.
- Maintain approved MCP server registries and versioning.

## Operational metrics

- Tool invocation count
- Tool latency
- Tool success/failure rate
- Number of tools registered with each agent
- Output token length by tool
- Rate-limit events

## Related concepts

- [MCP Security Risks](../risks/mcp-security-risks.md)
- [MCP Hosting Strategy](mcp-hosting-strategy.md)
"""),
    ]
    for rel, type_, title, desc, resource, tags, body in concepts:
        write_md(output_dir / rel, make_markdown(type_, title, desc, resource, tags, body, today))


def create_index(output_dir: Path):
    index = """---
type: bundle
title: MCP Knowledge Bundle
description: OKF bundle generated from MCP PDF sources for agent-friendly data sharing.
resource: ./
tags: [okf, mcp, agentic-ai, security, governance]
timestamp: {today}
---

# MCP Knowledge Bundle

This OKF bundle organizes knowledge extracted and curated from MCP-related PDF inputs.

## Sources

- [NSA MCP Security Design Considerations](sources/CSI_MCP_SECURITY.md)
- [Inside the MCP Protocol](sources/WJARR-2025-1401.md)
- [Model Context Protocol strategies on AWS](sources/mcp-strategies.md)

## Concepts

- [Model Context Protocol Overview](concepts/mcp-overview.md)
- [MCP Security Risks](risks/mcp-security-risks.md)
- [MCP Tool Design Strategy](strategies/mcp-tool-design-strategy.md)
- [MCP Hosting Strategy](strategies/mcp-hosting-strategy.md)
- [MCP Governance Strategy](strategies/mcp-governance-strategy.md)

## Suggested agent usage

1. Read this `index.md` first.
2. Open the concept most relevant to the user's question.
3. Follow relative links to risks, strategies, and source notes.
4. Use `catalog.json` for programmatic search.
""".format(today=date.today().isoformat())
    write_md(output_dir / "index.md", index)


def main():
    parser = argparse.ArgumentParser(description="Build OKF bundle from MCP PDFs")
    parser.add_argument("--input", default="input_pdfs")
    parser.add_argument("--output", default="okf_bundle")
    args = parser.parse_args()

    input_dir = Path(args.input)
    output_dir = Path(args.output)
    output_dir.mkdir(parents=True, exist_ok=True)

    create_source_docs(input_dir, output_dir)
    create_curated_concepts(output_dir)
    create_index(output_dir)
    records = build_catalog(output_dir)
    print(f"Generated OKF bundle at: {output_dir}")
    print(f"Catalog records: {len(records)}")

if __name__ == "__main__":
    main()
