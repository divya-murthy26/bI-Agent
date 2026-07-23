# Executive Architectural & Engineering Decision Log

**Project**: AI-Powered Business Intelligence Agent for Monday.com  
**Author**: Senior AI & Full Stack Engineering Team  
**Date**: July 23, 2026  

---

## 1. Executive Summary & Core Assumptions

The goal of this system is to bridge the gap between raw, operational board data stored in monday.com and executive-level strategic decision-making. Founders and leaders need immediate answers to high-stakes questions ("How is our pipeline?", "Where are execution bottlenecks?", "Which sectors drive our margin?").

### Key Assumptions:
1. **Dynamic Board Fetching over Hardcoding**:
   - The user will import CSVs manually into monday.com boards (**Deals** board & **Work Orders** board).
   - The system must *never* rely on hardcoded CSV snapshots. All calculations run on live board items dynamically fetched via monday.com's GraphQL API v2.
   - Column schemas in monday.com can contain slight naming variations (e.g. "Contract Value" vs "Deal Value" vs "Value", or "Due Date" vs "Deadline"). Our data cleaning layer assumes flexible title-to-key fuzzy mapping.

2. **Heterogeneous & Dirty Input Data**:
   - Real-world CSV imports contain missing values, unparsed currencies (`$450,000`, `320k`, `1.1M`), inconsistent sector titles (`energy`, `ENERGY `, `Energy Sector`), and missing close dates.
   - We assume data cleaning must be deterministic (Pandas-driven) rather than purely LLM-driven, ensuring numerical precision and auditable metrics.

3. **Multi-dimensional Intent & Ambiguity**:
   - Founder queries like *"Show revenue"* are inherently ambiguous. It could refer to *Closed Won Sales Revenue*, *Contracted Work Order Execution Value*, or *Sector Revenue Distribution*.
   - Rather than guessing, the agent must interrupt execution and present explicit clarification prompts with clear options.

---

## 2. Technical Trade-offs & Engineering Decisions

| Architecture Area | Options Considered | Selected Solution | Rationale & Trade-offs |
| :--- | :--- | :--- | :--- |
| **Data Fetching Layer** | REST APIs vs GraphQL API | **Monday.com GraphQL API v2** | GraphQL allows querying specific board items (`boards(ids: [...]) { items_page { items { column_values } } }`) in a single network round-trip, significantly reducing payloads and avoiding rate limits. |
| **Data Cleaning Engine** | In-prompt LLM cleaning vs Pandas DataFrames | **Pandas Preprocessing Layer (`data_cleaner.py`)** | **Trade-off**: LLMs can hallucinate math or fail on large datasets. Pandas provides deterministic date parsing, deduplication, regex currency stripping, and explicit Data Health Score tracking. |
| **Caching Strategy** | Redis vs In-Memory TTL Cache | **In-Memory TTL Cache (`cache.py`)** | For single-instance FastAPI deployments, an in-memory cache with a 300-second TTL eliminates external Redis infrastructure while protecting monday.com API rate limits. |
| **LLM Execution** | OpenAI Only vs Hybrid Deterministic Fallback | **Hybrid Deterministic Fallback Engine (`llm_service.py`)** | Ensures 100% operational uptime. If the user hasn't configured an `OPENAI_API_KEY`, the system falls back to structured heuristic synthesis rather than throwing 500 errors. |
| **Frontend Framework** | Plain React vs Next.js 14 App Router | **Next.js 14 + TailwindCSS** | Provides fast server rendering, seamless Vercel deployment, robust API routing, and sleek executive glassmorphic styling out-of-the-box. |

---

## 3. Leadership Update Interpretation & Design

The **Leadership Update** feature is engineered to serve as a weekly executive briefing for C-suite leaders and board members.

### Structural Composition:
1. **Executive Overview**: A 3-sentence summary of top-line revenue, open pipeline, win rate, and primary operational bottlenecks.
2. **Revenue & Pipeline Metrics**:
   - Closed Won Revenue vs. Average Deal Size.
   - Active Pipeline Value vs. Probability-Weighted Pipeline.
3. **Sector Revenue Contribution**: Percentage share breakdown highlighting top-performing industries and concentration risks.
4. **Delayed Work Orders Table**: Operational red flags showing stalled projects, customer names, contract values, and due dates.
5. **Key Executive Risks**: Automated risk identification (e.g. *"Top 2 sectors contribute over 74% of revenue"*).
6. **Strategic Action Plan**: 3 concrete, prioritized recommendations for the executive team.
7. **Data Quality Disclaimer**: Full transparency regarding missing close dates or unparsed values, guaranteeing executive trust.

---

## 4. Future Improvements & Scalability Roadmap

1. **Automated Monday.com Webhook Integration**:
   - Replace TTL cache polling with monday.com Webhooks (`item_created`, `column_value_changed`) for instant real-time metric recalculation.

2. **Automated Vector Embeddings for Unstructured Notes**:
   - Store deal communication logs and project status updates in a vector database (e.g. Qdrant or Pinecone) to perform RAG-driven qualitative root-cause analysis on project delays.

3. **Cross-Board Automated Write-Back**:
   - Allow founders to trigger automated actions back into monday.com directly from the chat interface (e.g., *"Flag Titan Automotive deal for executive review"*).

4. **Multi-Currency Conversion Engine**:
   - Integrate live exchange rates (ECB API) to normalize global deals into USD/EUR dynamically.
