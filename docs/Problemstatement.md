Problem Statement: Facts-Only Mutual Fund FAQ Assistant
1. The Context
In the Indian retail investment landscape, platforms like Groww have democratized access to mutual funds. However, a significant "Information Gap" exists between the high-level summaries provided on apps and the granular, legally binding details found in official Scheme Information Documents (SID) and Key Information Memorandums (KIM). Users often have specific, factual questions regarding exit loads, tax lock-ins, or procedural steps that require sifting through 50+ page PDFs.
2. The Problem
Data Fragmentation: Critical data is spread across AMC factsheets, SEBI circulars, and AMFI guidelines, making it hard for a layperson to find a single "source of truth."
The Hallucination Risk: Standard AI models often provide outdated or "creative" financial figures, which can lead to poor financial decisions.
The Advice Trap: Many automated tools inadvertently provide investment "opinions" (e.g., "This fund is good for long-term wealth"), violating the boundary between factual information and regulated investment advice.
3. Project Objective
To design and implement a Retrieval-Augmented Generation (RAG)-based assistant that serves as a "Fact-Checking Layer" for Groww users. The system must retrieve information exclusively from a curated corpus of official documents to provide concise, verifiable, and non-advisory responses.

4. Scope of Work
A. Corpus Definition
Focus: One selected Asset Management Company (AMC) and 3–5 specific schemes (covering diverse categories like Large-cap, Flexi-cap, and ELSS).
Data Sources: A controlled set of 15–25 official URLs including:
KIM/SID and Monthly Factsheets.
AMC FAQ pages and Statutory guidance from AMFI or SEBI.
Operational guides (e.g., how to download capital gains statements).
B. Functional Requirements
Factual Accuracy: Answer queries on Expense Ratios, Exit Loads, Riskometers, Benchmarks, and Minimum SIP amounts.
Response Constraints: * Limit responses to a maximum of 3 sentences.
Include exactly one clear citation link per answer.
Mandatory Footer: “Last updated from sources: <Date>”.
Strict Refusal Handling: The bot must detect and politely decline queries seeking investment advice (e.g., "Is this better than X?") or personal opinions, redirecting users to educational resources.
C. Technical Constraints
Privacy First: Zero collection of PII (PAN, Aadhaar, Account numbers).
No Comparisons: No return calculations or performance comparisons.
Multi-Threaded: Support for multiple independent user conversations simultaneously.

5. Success Criteria
The project will be evaluated based on its ability to:
Prioritize Accuracy over Intelligence: Providing a dry, factual answer is a success; providing a "smart" but unverified answer is a failure.
Maintain the Trust Loop: Every answer must be traceable to one of the 15–25 source URLs.
Adhere to Guardrails: 100% refusal rate for PII requests and investment recommendations.
Disclaimer: Facts-only. No investment advice.
