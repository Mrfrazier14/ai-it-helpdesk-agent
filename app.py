"""Local, rules-based routing for IT support intake."""

import re
from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="AI IT Help Desk Agent", version="0.1.0")

Category = Literal["security", "identity", "microsoft_365", "network", "endpoint", "general"]
Impact = Literal["individual", "team", "organization"]
Priority = Literal["P1", "P2", "P3"]

ROUTES: tuple[tuple[Category, str, str, tuple[str, ...]], ...] = (
    (
        "security", "Security Operations",
        "Record when the issue started and contact the security team through a trusted channel.",
        ("phishing", "ransomware", "malware", "account takeover", "unauthorized sign in",
         "compromised account", "account compromised"),
    ),
    (
        "identity", "Identity and Access",
        "Confirm the affected account and ask whether sign-in fails on another approved device.",
        ("mfa", "multi factor", "password reset", "forgot my password", "sign in",
         "locked out", "account locked"),
    ),
    (
        "microsoft_365", "Microsoft 365 Support",
        "Confirm the affected service and capture the error message with sensitive details removed.",
        ("outlook", "microsoft teams", "sharepoint", "onedrive", "microsoft 365"),
    ),
    (
        "network", "Network Operations",
        "Confirm the location and whether other users on the same connection are affected.",
        ("vpn", "wi fi", "wifi", "dns", "no internet", "network outage"),
    ),
    (
        "endpoint", "Endpoint Support",
        "Record the device model, operating system and any recent changes.",
        ("laptop", "desktop", "printer", "blue screen", "cannot boot", "won t boot"),
    ),
)


class Ticket(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    title: str = Field(min_length=1, max_length=160)
    description: str = Field(min_length=1, max_length=2000)
    impact: Impact = "individual"


class TriageResult(BaseModel):
    category: Category
    queue: str
    priority: Priority
    matched_terms: list[str]
    next_step: str


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/triage", response_model=TriageResult)
def triage(ticket: Ticket) -> TriageResult:
    normalized = " ".join(re.findall(r"[a-z0-9]+", f"{ticket.title} {ticket.description}".casefold()))
    searchable = f" {normalized} "
    category: Category = "general"
    queue = "Service Desk"
    next_step = "Confirm the affected service, when the issue started and how many users are affected."
    matched_terms: list[str] = []

    for route, route_queue, route_next_step, terms in ROUTES:
        matches = [term for term in terms if f" {term} " in searchable]
        if matches:
            category, queue, next_step, matched_terms = route, route_queue, route_next_step, matches
            break

    priority: Priority = "P3"
    if ticket.impact == "organization":
        priority = "P1"
    elif ticket.impact == "team" or category == "security":
        priority = "P2"

    return TriageResult(
        category=category,
        queue=queue,
        priority=priority,
        matched_terms=matched_terms,
        next_step=next_step,
    )
