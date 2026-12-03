# 🌐 NetSage AI

## Automated Network Diagnostic Platform

NetSage AI is an AI-assisted network troubleshooting platform designed for Cisco-style Packet Tracer and networking lab environments.

The system combines deterministic network checks with AI-assisted diagnosis and human review to provide a structured troubleshooting workflow.

---

## 📌 Project Overview

Network troubleshooting often requires analyzing:

- Network symptoms
- Topology information
- Cisco show-command outputs
- Configuration errors
- Routing and switching information
- ACL, NAT, DHCP and DNS configurations

NetSage AI helps organize this troubleshooting process into a single platform.

The system first performs deterministic checks on the available network evidence. It then generates a structured diagnosis containing the probable root cause, OSI layer, confidence, evidence, recommended command and proposed fix.

A human reviewer can then accept, edit or reject the recommendation.

---

## 🎯 Objectives

The main objectives of NetSage AI are:

1. Automate common network troubleshooting checks.
2. Analyze Cisco-style network evidence.
3. Identify probable network root causes.
4. Provide recommended diagnostic commands.
5. Suggest possible configuration fixes.
6. Maintain human oversight over AI recommendations.
7. Record human review decisions using an audit log.
8. Evaluate deterministic troubleshooting performance using predefined test cases.

---

## 🏗️ System Architecture

```text
                    ┌─────────────────────┐
                    │      User           │
                    │ Selects Network Case│
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Streamlit UI      │
                    │  NetSage AI App     │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │ Diagnostic Engine   │
                    └──────────┬──────────┘
                               │
                 ┌─────────────┴─────────────┐
                 │                           │
                 ▼                           ▼
       ┌──────────────────┐        ┌──────────────────┐
       │ Deterministic    │        │ AI Diagnosis     │
       │ Checker          │        │ Engine           │
       └────────┬─────────┘        └────────┬─────────┘
                │                           │
                └─────────────┬─────────────┘
                              ▼
                    ┌─────────────────────┐
                    │ Diagnosis Result    │
                    │ Root Cause          │
                    │ Evidence            │
                    │ OSI Layer           │
                    │ Next Command        │
                    │ Fix Steps           │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Human Review      │
                    │ Accept / Edit /     │
                    │ Reject              │
                    └──────────┬──────────┘
                               │
                               ▼
                    ┌─────────────────────┐
                    │   Audit Log         │
                    └─────────────────────┘