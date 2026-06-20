# Dlware: Roadmap for Future DDD & Feature Implementation

## 1. Executive Summary
The Dlware middleware has successfully transitioned to a "Deep DDD" architecture, featuring:
- **Rich Domain Entities** with encapsulated business logic.
- **Value Objects** for strict type and domain-rule enforcement.
- **Unit of Work (UoW) Pattern** for atomic transactions.
- **Infrastructure Decoupling** via clean Repository Interfaces.

The following roadmap outlines the next major architectural and functional milestones to achieve production readiness and commercial scalability.

---

## 2. Immediate Priorities (The "Reactive" Foundation)

### 2.1 Event Dispatcher Infrastructure
*   **Goal:** Implement a concrete Event Dispatcher that processes events collected by the UoW.
*   **Tasks:**
    *   Implement an asynchronous Event Dispatcher.
    *   Register the `InvoiceCreated` event handler to create `Outbox` entries.
    *   Create handlers for `InvoiceRegistered` and `TenantOnboarded`.

### 2.2 Observability & Reliability Hardening
*   **Goal:** Ensure the system is "live" and operationally safe before external traffic.
*   **Tasks:**
    *   **Audit Trail:** Implement an `AuditSubscriber` that records all sensitive events.
    *   **Dead-Letter Queue:** Add logic to handle permanently failed outbox entries (alerts for human intervention).
    *   **Health Dashboard:** Complete the `SLA Dashboard` (Phase 2 Roadmap) using the new domain events for metrics.

---

## 3. Commercial & Enterprise Features

### 3.1 Metering & Billing (Phase 2/5 Roadmap)
*   **Goal:** Enable commercial viability through usage-based billing.
*   **Tasks:**
    *   **Usage Service:** Create an `Application Service` to aggregate invoice/API call counts.
    *   **Rate Limits/Caps:** Implement hard/soft limits based on billing plans (stored as Tenant metadata).

### 3.2 Connector Ecosystem
*   **Goal:** Enable expansion via partners (e.g., Odoo, SAP).
*   **Tasks:**
    *   **SDK Development:** Expose domain-level primitives via a clean Python/JS SDK.
    *   **Odoo Connector Pilot:** Build the first partner integration using the new repository/event architecture.

### 4. Technical Debt & Evolution
*   **Database Migration:** Fully migrate all hard-coded SQL/ORM usage to the repository interfaces (the cleanup started in Phase 2).
*   **HSM Integration:** Transition from `OpenBao` to `PKCS#11` for hardware-backed signing as volume increases.

---

## 5. Summary of Implementation Blocks

| Priority | Feature | DDD Impact |
|:---|:---|:---|
| **P0** | Event Dispatcher & Subscribers | Completes the decoupling started in Phase 3. |
| **P0** | Audit Trail | Compliance requirement for enterprise customers. |
| **P1** | Billing & Metering | Essential for GTM strategy. |
| **P2** | Connector Pilot | Slower, strategic GTM expansion. |

---

**Document Owner:** Engineering Leadership  
**Confidential - BirrLink Financial Technologies S.C.**
