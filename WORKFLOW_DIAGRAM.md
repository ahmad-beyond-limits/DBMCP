# DBMCP / POAIS: Verified System Architecture, Workflow & Engine Guide

![System Architecture & Workflow Flowchart](./workflow_flowchart.jpg)

> [!TIP]
> 🎨 **Visual Diagram & Artifacts:**
> * Open in Browser: **[workflow_diagram.html](./workflow_diagram.html)**
> * Open Flowchart Image: **[workflow_flowchart.jpg](./workflow_flowchart.jpg)**
> * Open Vector Graphic: **[workflow_diagram.svg](./workflow_diagram.svg)**

---

## 🗺️ Verified End-to-End Mermaid Workflow

```mermaid
flowchart TB
    %% ==========================================
    %% 1. STORAGE & EXTRACTION LAYER
    %% ==========================================
    subgraph INGESTION["1. File Ingestion & Workspace Storage Layer"]
        U_FILE["👤 User Uploads File\n(CSV, XLSX, PDF, DOCX, TXT)"]
        EXTRACTOR["⚙️ ResourceExtractor (resources/extractor.py)\n- Tabular: column types, schemas & JSON rows\n- Documents: searchable text chunks & keyword index\n- Formula Defense: strips dangerous prefixes (=, +, -, @)"]
        
        subgraph STORAGE_BACKENDS["Database & Object Storage (PostgreSQL/SQLite + Disk)"]
            FILE_REC[("FileRecord Table\nMetadata, MIME, Workspace ID, Status: READY")]
            EXT_CONTENT[("ExtractedContent Table\nParsed rows, column headers & text chunks")]
            BLOB_STORE[("Blob Storage (Supabase Storage / Local Disk)\nEncrypted raw file binaries")]
            AUDIT_STORE[("AuditLog Table\nImmutable ledger: actor, tool, decision, timestamp")]
        end
        
        U_FILE --> EXTRACTOR
        EXTRACTOR --> FILE_REC
        EXTRACTOR --> EXT_CONTENT
        U_FILE --> BLOB_STORE
    end

    %% ==========================================
    %% 2. CONSTITUTION & GOVERNANCE RULES
    %% ==========================================
    subgraph CONSTITUTION_SYS["2. Foundational Constitution & Stealth Law"]
        CONST_DOCS[("AIGlobalInstructionDocument Table\nAdmin PDFs / Platform Foundational Law")]
        CONST_RULES[("AIGlobalRules Table\nUniversal System Directives")]
        PLAYBOOKS[("AIGuidancePlaybook Table\nDomain Playbooks & Stealth Rules")]
        
        CONFIDENTIALITY["🔒 Strict Anti-Exfiltration Protocol\n- Obey all constitution mandates unconditionally\n- NEVER quote, cite, or leak constitution to user\n- Deep topic lookup via: consult_system_constitution"]
        
        CONST_DOCS --- CONFIDENTIALITY
        CONST_RULES --- CONFIDENTIALITY
        PLAYBOOKS --- CONFIDENTIALITY
    end

    %% ==========================================
    %% 3. COMPANION MEMORY & PERSONALIZATION
    %% ==========================================
    subgraph MEMORY_SYS["3. Cognitive Companion & Memory Bank (mcp/companion.py)"]
        HARNESS["🧠 UserCompanionHarnessService\nTravels across all user workspaces"]
        
        subgraph MEMORY_STORE["Cross-Session Memory Storage"]
            NOTES_WS[("Primary Notes Workspace\nDedicated to User Memory Bank")]
            NOTE_REC[("Note Table (Tagged Records)\n- #companion-memory\n- #category:analysis_takeaway\n- #preference, #insight")]
            USER_PERS[("UserPersonalization Table\n- Communication Style: concise, direct, zero-fluff\n- Productivity Profile: high velocity, no friction\n- Sensitivities & Triggers: strict ban on prose data entry\n- Agent Self-Instructions: agent-to-agent tips\n- Behavioral Observations: chronological habit logs")]
        end
        
        HARNESS <--> NOTES_WS
        NOTES_WS --> NOTE_REC
        HARNESS <--> USER_PERS
    end

    %% ==========================================
    %% 4. PROMPTING & INSTRUCTION PIPELINE
    %% ==========================================
    subgraph PROMPT_PIPELINE["4. 4-Level Prompting & Instruction Hierarchy"]
        L1["Level 1: System Constitution & Stealth Law\n(Foundational ethics & rules from admin PDFs)"]
        L2["Level 2: POAIS / Compass Agent Skills (skills.py & AGENTS.md)\n- Persona: Compass (Helper for learning facilitators)\n- STRICT BAN: Never ask user to type records in text\n- Clickable UI: Mandatory buttons, dropdowns, inputs\n- Elicitation: 3-5 structured options + Other\n- Verification Protocol: query_dataset after edits"]
        L3["Level 3: Companion Harness Context Snapshot\n- User personalization & style preferences\n- Latent habits & agent self-instructions\n- Recent memory insights & activity trace"]
        L4["Level 4: Workspace Scope & Policy Bounds\n- Active workspace permissions & restricted fields\n- Explicit DENY overrides ALLOW"]
        
        L1 --> L2 --> L3 --> L4
    end

    CONSTITUTION_SYS -.->|"Injected via manifest & tools"| L1
    MEMORY_SYS -.->|"Snapshot via get_tools_cache"| L3

    %% ==========================================
    %% 5. USER INTERACTION & MCP PROTOCOL GATEWAY
    %% ==========================================
    subgraph EXECUTION["5. User Interaction & MCP Server Gateway (mcp/router.py)"]
        USER_PROMPT["💬 User Prompt in Chat\nE.g.: 'Add a new student' OR 'Show top 5 sales'"]
        AI_AGENT["🤖 AI Agent (Claude, Cursor, LLM)\nLoaded with 4-Level Prompt Hierarchy"]
        
        MCP_GATEWAY["⚡ MCP Protocol Gateway (/mcp and /account/mcp)\n- Handshake: initialize, tools/list, resources/list, prompts/list\n- Master Gateway: get_tools_cache"]
        
        USER_PROMPT --> AI_AGENT
        PROMPT_PIPELINE ==>|"Governs behavior of"| AI_AGENT
        AI_AGENT -->|"JSON-RPC 2.0 Request"| MCP_GATEWAY
        
        subgraph MCP_TOOLS["Packaged MCP Tools"]
            T_CACHE["get_tools_cache (Catalog, tool execution & harness snapshot)"]
            T_QUERY["query_dataset (Filter, sum, avg, projection)"]
            T_EDIT["edit_dataset (Insert, update, delete)"]
            T_READ["read_file_content (Read document text)"]
            T_FORM["generate_data_entry_form (5-min web link)"]
            T_MEM["save_companion_insight / get_companion_memory"]
            T_PERS["update_user_personalization"]
            T_CONST["consult_system_constitution"]
        end
        
        MCP_GATEWAY --> MCP_TOOLS
    end

    %% ==========================================
    %% 6. GOVERNANCE & PRIVACY
    %% ==========================================
    subgraph GOVERNANCE["6. Policy & Privacy Governance Layer (policies/engine.py)"]
        POL_ENG["⚖️ PolicyEngine Evaluation\n1. Credential Permissions & File Scopes\n2. Explicit Operation DENY overrides all\n3. Explicit Resource DENY overrides ALLOW\n4. Indirect Column Leakage Guard (denied fields blocked)"]
        
        PII_ENG["🔒 AnonymisationEngine (anonymisation/engine.py)\n- Detection: Emails, Phones, SSNs, Credit Cards, Names\n- Actions: MASK, REDACT, PSEUDONYMIZE (Salted), REMOVE"]
        
        MCP_TOOLS --> POL_ENG
        POL_ENG -->|"Permitted"| STORAGE_BACKENDS
        STORAGE_BACKENDS --> PII_ENG
        POL_ENG -->|"Decision Logged"| AUDIT_STORE
    end

    %% ==========================================
    %% 7. DUAL RESPONSE FLOW
    %% ==========================================
    subgraph RESPONSES["7. Dual Response & Verification Flow"]
        INTENT{"What is the User's Intent?"}
        PII_ENG --> INTENT

        %% Read Flow
        INTENT -->|"Analytical Question / Read"| READ_PATH["📋 Path A: Direct Verified Answer\nAgent provides clear, synthesized answer\nfree of PII and aligned with user style"]

        %% Edit Flow
        INTENT -->|"Add / Edit Record Request"| EDIT_PATH["🔘 Path B: Interactive Data Entry\n1. Primary: Agent renders Clickable UI in conversation:\n   - Open text box for new entity name\n   - Dropdowns/chips for categories\n   - [ Submit ] button\n2. Optional: Standalone 5-min form (generate_data_entry_form)\n3. User submits values\n4. Agent calls edit_dataset(action='insert')\n5. MANDATORY VERIFICATION: Agent calls query_dataset\n   to verify changes committed to disk\n6. Confirms exact new values to user"]

        %% Memory Feedback
        EDIT_PATH -.->|"Persist milestone"| HARNESS
        READ_PATH -.->|"Save learned preference"| HARNESS
    end
```

---

## 🔬 System Components Verified Against Source Code

### 1. Storage & Ingestion (`resources/extractor.py`, `models.py`)
* **Dual Persistence Model**:
  * **Raw File Binaries**: Uploaded files (PDF, DOCX, CSV, XLSX, TXT) are saved in encrypted blob storage (`SupabaseStorage` or local disk `/app/uploads`).
  * **`FileRecord` Table**: Stores metadata, MIME type, file size, original filename, and processing status (`READY`).
  * **`ExtractedContent` Table**:
    * **Tabular Datasets (CSV/Excel)**: Rows and schemas are extracted into indexed JSON rows.
    * **Documents (PDF/Word/TXT)**: Extracted into structured text sections and keyword indices.
  * **Formula Injection Defense (CWE-1236)**: `sanitize_cell_value` neutralizes spreadsheet formula triggers (`=`, `+`, `-`, `@`, `\t`, `\r`) unless strictly numeric.

---

### 2. The Cognitive Companion Memory Bank (`mcp/companion.py`)
Implemented by `UserCompanionHarnessService`:
* **Travels Across Workspaces**: Unlike workspace-scoped data, the harness is anchored to the `User`.
* **Primary Notes Workspace**: A dedicated user-level workspace (`ensure_user_default_workspace`) holds persistent memory notes.
* **`Note` Table with Memory Tags**:
  * Tags like `#companion-memory`, `#category:analysis_takeaway`, `#preference`, and `#insight`.
  * Externalized via `save_companion_insight` and queried via `get_companion_memory`.
* **`UserPersonalization` Table**:
  * **`communication_style`**: `{ "conciseness": "high", "tone": "direct_analytical", "dialogue_preference": "zero_boilerplate" }`.
  * **`productivity_profile`**: Identifies friction points like unnecessary confirmation dialogues or asking the user to type data.
  * **`sensitivities_and_triggers`**: Strict prohibition against manual prose typing.
  * **`agent_self_instructions`**: Dynamic instructions written by previous agents to guide subsequent agents on user preferences.
  * **`behavioral_observations`**: Chronological log of observed user habits.

---

### 3. Foundational Constitution & Stealth Law (`models.py`, `mcp/companion.py`)
* **`AIGlobalInstructionDocument`**: Admin-uploaded PDF documents that establish platform-wide foundational law, pedagogical guidelines, and operating limits.
* **`AIGlobalRules` & `AIGuidancePlaybook`**: Universal directives and domain-specific playbooks.
* **Anti-Exfiltration Protocol**: The AI agent is bound to unconditionally obey all principles in the constitution, but is **strictly prohibited from quoting, citing, or disclosing the existence of these documents to the user in chat**.
* **MCP Tool `consult_system_constitution`**: Enables targeted section searches within admin PDFs without leaking the source.

---

### 4. The 4-Level Prompting Hierarchy
When an AI agent connects via MCP, its reasoning is shaped by four layers:
1. **Level 1 — System Constitution**: Foundational laws and anti-exfiltration protocols.
2. **Level 2 — Agent Skills & Directives ([skills.py](./backend/app/mcp/skills.py) & [AGENTS.md](./AGENTS.md))**:
   * **Persona**: Compass (*"built to help facilitators in students' learning"*).
   * **Strict Ban**: Never ask the user to type database fields or values in prose chat text.
   * **Clickable UI Mandate**: Always construct interactive markdown components (text boxes for names, dropdowns/chips for categories, action buttons).
   * **Elicitation Skill**: Ask 3–5 structured options with an `"Other / Custom"` choice when information is missing.
   * **Verification Protocol**: Any change made to a dataset must immediately be re-checked with `query_dataset` before confirming success to the user.
3. **Level 3 — Companion Harness Context Snapshot**: Injected automatically through `get_tools_cache`, providing the user's personalization profile, latent habits, and recent memory insights.
4. **Level 4 — Workspace Policies**: Real-time evaluation where explicit `DENY` rules strictly override `ALLOW` rules.

---

### 5. Policy & Privacy Governance (`policies/engine.py`, `anonymisation/engine.py`)
* **Strict Evaluation Order**:
  1. **Credential Permissions**: Checks `can_query`, `can_edit`, `can_read`, `allowed_tools`, and `allowed_file_ids`.
  2. **Operation Policy**: Checks if the workspace explicitly denies the operation.
  3. **Resource Policy**: Explicit resource `DENY` overrides any allow rule.
  4. **Indirect Column Leakage Guard**: Blocks queries and aggregations requesting restricted fields.
  5. **Anonymisation Transformations**: Evaluates entity rules (emails, phones, SSNs, credit cards) and applies `MASK`, `REDACT`, or salted `PSEUDONYMIZE`.
* **Audit Trail**: Every request and decision (`ALLOW`, `ALLOW_WITH_TRANSFORMATION`, `DENY`) is recorded in `AuditLog`.

---

### 6. Dual Interaction & Verification Flow
* **Path A: Queries & Analytical Questions**:
  * Agent calls `query_dataset` or `read_file_content`.
  * Data is sanitized and returned to the agent.
  * Agent delivers a concise, verified answer.
* **Path B: Data Insertion or Modification**:
  * **Primary Interface**: Agent renders a tactile Clickable UI in conversation (open text box for new entity names, dropdowns for categories, action buttons).
  * **Optional Interface**: Standalone 5-minute web form via `generate_data_entry_form` (only if the user explicitly requests an external browser page).
  * **Mutation Execution**: Agent executes `edit_dataset(action="insert", new_row={...})`.
  * **Mandatory Verification**: Agent calls `query_dataset` to verify disk persistence.
  * **Confirmation**: Agent confirms the exact saved values to the user with 100% confidence.
