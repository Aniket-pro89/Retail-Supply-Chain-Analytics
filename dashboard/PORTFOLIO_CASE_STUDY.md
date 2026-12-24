# Analyst walkthrough

1. Define the stakeholder decision: investigate delivery reliability, refund exposure and inventory replenishment.
2. Identify the grain: line, order/shipment, return record, product/warehouse snapshot.
3. Generate synthetic data and run the domain checks. Review the manifest and intentionally corrupt a test record to prove that validation catches it.
4. Reconcile completed revenue, margin, orders, refunds and freight to source facts; then execute PostgreSQL parity checks.
5. Explore the filtered dashboard. Explain which filters affect which facts and why freight is not additive across product categories.
6. Present findings from the regenerated business report, not historical screenshots. Explain the difference between an observation, a hypothetical scenario and real measured impact.
7. Discuss limitations: static costs and simulated patterns, one inventory snapshot, no causal test, no completed native PBIX.

Use the canonical metric contract and reproduce the calculations yourself. Never describe simulated savings as real results.
