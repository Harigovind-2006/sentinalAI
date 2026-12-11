# SentinelAI -- Product Requirements Document (PRD)

**Project title:** SentinelAI -- Autonomous Cybersecurity Investigation
and Threat Intelligence Platform\
**Project category:** Artificial Intelligence / Cybersecurity\
**Project type:** Full-stack course project\
**Core technologies:** Retrieval-Augmented Generation (RAG), Multi-Agent
Systems, LLMs, Security Analytics

------------------------------------------------------------------------

## 1. Product Overview

SentinelAI is an AI-powered cybersecurity investigation platform that
helps security analysts identify suspicious activities, investigate
security incidents, and understand potential threats.

The system analyzes uploaded security logs, extracts suspicious events,
retrieves relevant cybersecurity knowledge using RAG, and coordinates
specialized AI agents to investigate incidents and generate
evidence-backed reports.

**Core idea:** Rather than simply flagging suspicious events, SentinelAI
helps explain what may have happened, what evidence supports the
assessment, and what defensive actions an analyst could consider.

## 2. Problem Statement

Security teams deal with large volumes of system logs, authentication
records, network events, and security alerts. Manually investigating
these records is time-consuming and requires knowledge of attack
patterns, security frameworks, and incident-response procedures.

Traditional monitoring systems can identify suspicious patterns but may
provide limited contextual explanations. SentinelAI addresses this
challenge by combining security-event analysis, cybersecurity knowledge
retrieval, and multi-agent investigation in one platform.

## 3. Product Objectives

1.  Analyze uploaded security logs automatically.
2.  Identify suspicious activities and potential security incidents.
3.  Retrieve relevant cybersecurity knowledge using RAG.
4.  Coordinate specialized AI agents for incident investigation.
5.  Generate explainable investigation reports with supporting evidence.
6.  Recommend appropriate defensive response procedures.
7.  Maintain investigation history and incident records.

## 4. Target Users

  -----------------------------------------------------------------------
  User                                Purpose
  ----------------------------------- -----------------------------------
  Security Analyst                    Investigate suspicious activities

  SOC Analyst                         Review and prioritize security
                                      alerts

  System Administrator                Understand system-level security
                                      events

  Cybersecurity Student               Learn security incident
                                      investigation

  Security Researcher                 Analyze attack patterns and threat
                                      intelligence
  -----------------------------------------------------------------------

## 5. Core Features

### 5.1 Security Dashboard

-   Total security events processed.
-   Suspicious activity count.
-   Incident severity distribution.
-   Recent investigations.
-   Threat activity timeline.

### 5.2 Log Ingestion and Analysis

-   Upload CSV, JSON, and TXT security logs.
-   Parse timestamps, IP addresses, usernames, and event types.
-   Normalize different log formats.
-   Detect unusual authentication and network activity.
-   Display parsed events and detection evidence.
-   Validate file type, size, and content before processing.

### 5.3 RAG-Based Threat Intelligence

-   Build a cybersecurity knowledge base.
-   Index security documentation and threat intelligence.
-   Retrieve relevant attack techniques and defensive guidance.
-   Reference sources such as MITRE ATT&CK, OWASP, NIST, and CISA.
-   Provide citations and source metadata for retrieved information.

### 5.4 Multi-Agent Investigation

-   Coordinate multiple specialized agents.
-   Share structured investigation evidence.
-   Analyze suspicious patterns and event sequences.
-   Validate findings against retrieved knowledge.
-   Generate a final incident report.

### 5.5 Incident Management

-   View investigated incidents.
-   Assign severity, confidence, and status.
-   Track investigation progress.
-   Generate downloadable reports.
-   Maintain investigation history.

## 6. Multi-Agent Architecture

The system uses **LangGraph** to orchestrate specialized agents.

  -----------------------------------------------------------------------
  Agent                   Responsibility          Expected Output
  ----------------------- ----------------------- -----------------------
  Log Analysis Agent      Parse events and        Structured suspicious
                          identify suspicious     events
                          patterns                

  Threat Intelligence     Retrieve relevant       Threat context with
  Agent                   attack patterns and     citations
                          techniques using RAG    

  Investigation Agent     Correlate events and    Evidence-backed
                          investigate possible    findings
                          attacks                 

  Risk Assessment Agent   Assess severity,        Risk assessment
                          impact, and confidence  

  Response Agent          Recommend defensive     Prioritized
                          actions                 recommendations

  Report Generator Agent  Produce a structured    Final investigation
                          incident report         report
  -----------------------------------------------------------------------

### 6.1 Agent Workflow

1.  User uploads a security log file.
2.  The log parser validates, parses, and normalizes events.
3.  A deterministic detection engine identifies suspicious events.
4.  The Threat Intelligence Agent retrieves relevant cybersecurity
    material through RAG.
5.  The Investigation Agent correlates the event data and retrieved
    evidence.
6.  The Risk Assessment Agent estimates severity and confidence.
7.  The Response Agent proposes defensive measures for analyst review.
8.  The Report Generator Agent creates the final report.
9.  The application stores the investigation and displays its results.

**Design principle:** Use deterministic parsing and detection rules for
initial event analysis. Use agents for contextual investigation and
reasoning. This improves reproducibility and reduces unsupported LLM
conclusions.

## 7. RAG Architecture

### 7.1 Knowledge Base Sources

  Source                   Intended Information
  ------------------------ -------------------------------------------
  MITRE ATT&CK             Attack tactics and techniques
  OWASP                    Application security guidance
  NIST SP 800-61           Incident-handling guidance
  CISA                     Defensive recommendations and advisories
  Internal documentation   Organization-specific security procedures

Only use documents that the project team is authorized to use. Store
source name, version, URL, and retrieval date as metadata where
available.

### 7.2 RAG Pipeline

1.  Collect cybersecurity documents.
2.  Extract text from PDF, HTML, and Markdown.
3.  Split documents into meaningful chunks.
4.  Generate embeddings using Sentence Transformers.
5.  Store embeddings and metadata in ChromaDB.
6.  Retrieve relevant chunks for a suspicious event or analyst query.
7.  Pass retrieved evidence to the investigation agents.
8.  Generate responses with source references and citations.

### 7.3 Example Use Case

A log contains repeated failed login attempts followed by a successful
login from an unusual source. SentinelAI retrieves relevant
authentication attack techniques and investigation guidance. The
Investigation Agent evaluates whether the sequence is consistent with
possible credential compromise and identifies the evidence and
uncertainties.

The system must label this as a **potential incident**, not
automatically claim that an account was compromised.

## 8. User Workflow

1.  User logs into SentinelAI.
2.  User opens the security dashboard.
3.  User creates or selects a project.
4.  User uploads a security log file.
5.  The system validates and parses the file.
6.  The detection engine identifies suspicious events.
7.  User starts an AI investigation.
8.  LangGraph coordinates the specialized agents.
9.  RAG retrieves relevant cybersecurity evidence.
10. Agents assess the incident and prepare recommendations.
11. User reviews the final report and supporting evidence.

## 9. Functional Requirements

  ID      Requirement                                  Priority
  ------- -------------------------------------------- ----------
  FR-01   User registration and login                  High
  FR-02   Upload security log files                    High
  FR-03   Parse and normalize uploaded logs            High
  FR-04   Detect suspicious activities                 High
  FR-05   Retrieve cybersecurity knowledge using RAG   High
  FR-06   Execute multi-agent investigations           High
  FR-07   Generate evidence-backed reports             High
  FR-08   Display incident severity and confidence     High
  FR-09   Store investigation history                  Medium
  FR-10   Download reports as PDF                      Medium
  FR-11   Search previous incidents                    Medium
  FR-12   Manage cybersecurity knowledge documents     Medium

## 10. Non-Functional Requirements

-   **Security:** Protect uploaded logs, credentials, and user
    information.
-   **Performance:** Process reasonably sized log files efficiently.
-   **Reliability:** Handle malformed logs and failed agent executions
    gracefully.
-   **Explainability:** Link findings to original log events and
    retrieved documents.
-   **Scalability:** Support multiple users and projects.
-   **Maintainability:** Keep agents, detection rules, and RAG
    components modular.
-   **Auditability:** Record investigation steps, agent outputs, and
    status changes.
-   **Privacy:** Avoid sending unnecessary sensitive log data to
    external LLM providers; redact sensitive fields where appropriate.

## 11. Technology Stack

  Layer                 Technology
  --------------------- ---------------------------
  Frontend              React + Vite + TypeScript
  Styling               Tailwind CSS
  Backend               Python + FastAPI
  Agent orchestration   LangGraph
  LLM                   Gemini API
  RAG framework         LangChain
  Embeddings            Sentence Transformers
  Vector database       ChromaDB
  Relational database   Supabase PostgreSQL
  Authentication        Supabase Auth
  Visualization         Recharts
  Deployment            Vercel + Render

## 12. Database Design

The following relational tables are proposed:

  -----------------------------------------------------------------------
  Table                               Important Fields
  ----------------------------------- -----------------------------------
  users                               id, email, created_at

  projects                            id, user_id, name, created_at

  uploaded_files                      id, project_id, filename,
                                      file_type, upload_status

  security_events                     id, file_id, timestamp, source_ip,
                                      event_type, raw_data

  incidents                           id, project_id, title, severity,
                                      confidence, status

  incident_evidence                   id, incident_id, event_id,
                                      description, source_reference

  investigations                      id, incident_id, status,
                                      started_at, completed_at

  agent_executions                    id, investigation_id, agent_name,
                                      output, status

  knowledge_documents                 id, title, source, version,
                                      indexed_at

  reports                             id, incident_id, report_content,
                                      created_at
  -----------------------------------------------------------------------

ChromaDB separately stores document embeddings and metadata. Relational
records should use appropriate foreign keys, indexes, access controls,
and retention policies.

## 13. Proposed API Endpoints

  Method   Endpoint                     Purpose
  -------- ---------------------------- -------------------------------
  POST     `/api/auth/register`         Register user
  POST     `/api/projects`              Create project
  GET      `/api/projects`              List projects
  POST     `/api/logs/upload`           Upload security logs
  GET      `/api/logs/{id}`             View parsed logs
  POST     `/api/investigations`        Start investigation
  GET      `/api/investigations/{id}`   View investigation
  GET      `/api/incidents`             List incidents
  GET      `/api/incidents/{id}`        View incident details
  POST     `/api/knowledge/index`       Index knowledge documents
  POST     `/api/knowledge/query`       Perform RAG query
  GET      `/api/reports/{id}`          Retrieve investigation report

All endpoints must enforce authentication and project-level
authorization. Long-running investigations should return a job or
investigation ID so the frontend can poll for status or receive progress
updates.

## 14. User Interface Pages

1.  **Login and Registration:** Secure user access.
2.  **Dashboard:** Security overview, incident statistics, and recent
    activity.
3.  **Log Explorer:** Uploaded logs, parsed events, and filters.
4.  **AI Investigation:** Agent progress, retrieved evidence, findings,
    and recommendations.
5.  **Incident Details:** Severity, confidence, timeline, and supporting
    events.
6.  **Reports:** Investigation reports and export options.
7.  **Settings:** User preferences and project configuration.

## 15. Project Scope

### 15.1 Minimum Viable Product (MVP)

-   User authentication.
-   Security log upload and parsing.
-   Rule-based suspicious-event detection.
-   Cybersecurity document ingestion.
-   Vector embeddings and retrieval.
-   At least four specialized AI agents.
-   LangGraph orchestration.
-   Incident report generation.
-   Evidence and source citations.

### 15.2 Advanced Features

-   Live log streaming.
-   MITRE ATT&CK technique mapping.
-   IP reputation enrichment using trusted threat-intelligence sources.
-   Agent execution visualization.
-   Natural-language security log queries.
-   Incident correlation across multiple log files.
-   Human approval workflow for response recommendations.

### 15.3 Out of Scope

-   Autonomous blocking of IP addresses.
-   Disabling user accounts.
-   Modifying production firewalls.
-   Executing commands on production systems.
-   Replacing a production SIEM or a qualified security operations team.

The course prototype is an investigation and decision-support tool.
Response actions remain recommendations requiring human review.

## 16. Evaluation Metrics

  Component         Evaluation
  ----------------- ------------------------------------------
  Log detection     Precision, recall, F1-score
  RAG retrieval     Recall@K, Precision@K
  RAG answers       Faithfulness and citation accuracy
  Agent system      Task completion rate and output validity
  Risk assessment   Agreement with labeled test cases
  Application       Response time and error rate

Use labeled synthetic security logs and a documented test dataset.
Compare the rule-based detection baseline with AI-assisted investigation
results. Record test conditions and known limitations.

## 17. Team Responsibilities

Suggested division for a four-member team:

  -----------------------------------------------------------------------
  Member                  Responsibility          Main Ownership
  ----------------------- ----------------------- -----------------------
  Member 1                Frontend development    React dashboard and UI

  Member 2                Backend and database    FastAPI,
                                                  authentication, APIs,
                                                  Supabase

  Member 3                RAG pipeline            Ingestion, chunking,
                                                  embeddings, retrieval

  Member 4                Agents and              LangGraph, agent tools,
                          orchestration           investigation workflow
  -----------------------------------------------------------------------

All team members should understand the overall architecture and agree on
API contracts and shared data models before parallel development.

## 18. Development Milestones

  -----------------------------------------------------------------------
  Milestone                           Deliverable
  ----------------------------------- -----------------------------------
  1\. Foundation                      Authentication, dashboard, project
                                      management, database

  2\. Security Analytics              Log upload, parsing, normalization,
                                      rule-based detection

  3\. RAG Implementation              Document ingestion, chunking,
                                      embeddings, retrieval, citations

  4\. Agent Development               Specialized agents and LangGraph
                                      orchestration

  5\. Integration                     Connect frontend, backend, RAG, and
                                      agent workflows

  6\. Testing and Deployment          Evaluate detection, retrieval,
                                      agent quality, and application
                                      reliability
  -----------------------------------------------------------------------

## 19. Final Deliverables

1.  Working full-stack SentinelAI application.
2.  RAG-powered cybersecurity knowledge base.
3.  Multi-agent investigation workflow.
4.  Security log analysis module.
5.  Evidence-backed incident reports.
6.  Technical documentation and architecture diagrams.
7.  Evaluation results and project demonstration.

## 20. Project Vision

**SentinelAI -- Autonomous Cybersecurity Investigation and Threat
Intelligence Platform**

To develop an intelligent cybersecurity investigation assistant that
combines security-event analysis, Retrieval-Augmented Generation, and
specialized AI agents to help analysts understand, investigate, and
respond to potential security incidents.

**Expected outcome:** A functional cybersecurity investigation platform
demonstrating practical RAG, multi-agent orchestration, tool usage,
explainable AI, and full-stack development.

------------------------------------------------------------------------

*Document status: Initial PRD draft. Requirements, data sources,
evaluation datasets, and implementation scope should be reviewed and
approved by the project team before development.*
