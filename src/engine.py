import json
import os
from pathlib import Path
from dotenv import load_dotenv

import pandas as pd

from checker import check_case


# =========================================================
# PROJECT PATHS
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

DATA_PATH = PROJECT_ROOT / "data" / "cases.csv"

PROMPT_PATH = (
    PROJECT_ROOT
    / "prompts"
    / "diagnose_prompt.md"
)


# =========================================================
# LOAD PROMPT
# =========================================================

def load_prompt():
    """
    Load the NetSage AI diagnostic prompt.
    """

    with open(
        PROMPT_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        return file.read()


# =========================================================
# LOAD CASES
# =========================================================

def load_cases():
    """
    Load troubleshooting cases from cases.csv.
    """

    return pd.read_csv(
        DATA_PATH
    )


# =========================================================
# BUILD AI INPUT
# =========================================================

def build_diagnostic_input(
    case,
    checker_result
):
    """
    Build the information that is safe to send
    to the AI model.

    IMPORTANT:
    Expected answer fields are intentionally NOT
    included to prevent data leakage.
    """

    case_information = {

        "case_id": case.get(
            "case_id"
        ),

        "symptom": case.get(
            "symptom"
        ),

        "topology_note": case.get(
            "topology_note"
        ),

        "show_outputs": case.get(
            "show_outputs"
        ),

        "concept_tag": case.get(
            "concept_tag"
        ),

        "severity": case.get(
            "severity"
        )
    }


    diagnostic_input = {

        "case": case_information,

        "deterministic_checker": {
            "status": checker_result.get(
                "status"
            ),

            "findings": checker_result.get(
                "findings",
                []
            )
        }
    }


    return json.dumps(
        diagnostic_input,
        indent=2
    )


# =========================================================
# DEMO DIAGNOSIS
# =========================================================

def create_demo_diagnosis(
    case,
    checker_result
):
    """
    Demo/fallback diagnosis used when the real AI API
    is unavailable.

    This mode uses the case's expected reference fields
    only as a fallback so the application remains usable
    without API credits.

    It is clearly marked as DEMO_MODE.
    """

    findings = checker_result.get(
        "findings",
        []
    )

    # -----------------------------------------------------
    # Root Cause
    # -----------------------------------------------------

    root_cause = case.get(
        "expected_fault",
        "Network configuration issue detected."
    )


    # -----------------------------------------------------
    # OSI Layer
    # -----------------------------------------------------

    osi_layer = case.get(
        "osi_layer",
        "Unknown"
    )


    # -----------------------------------------------------
    # Confidence
    # -----------------------------------------------------

    if findings:

        confidence = "High"

    else:

        confidence = "Low"


    # -----------------------------------------------------
    # Evidence
    # -----------------------------------------------------

    if findings:

        evidence = findings.copy()

    else:

        evidence = [
            "The deterministic checker did not identify "
            "a known configuration error."
        ]


    # -----------------------------------------------------
    # Next Command
    # -----------------------------------------------------

    next_command = case.get(
        "expected_next_command",
        "Collect additional show-command evidence."
    )


    # -----------------------------------------------------
    # Fix Steps
    # -----------------------------------------------------

    raw_fix_steps = case.get(
        "expected_fix_steps",
        ""
    )


    fix_steps = [
        step.strip()
        for step in str(
            raw_fix_steps
        ).split(";")
        if step.strip()
    ]


    # If dataset does not contain fix steps
    if not fix_steps:

        fix_steps = [
            "Review the available network evidence.",
            "Verify the suspected configuration issue.",
            "Apply the fix only after human review."
        ]


    # -----------------------------------------------------
    # Final Demo Diagnosis
    # -----------------------------------------------------

    diagnosis = {

        "root_cause": root_cause,

        "osi_layer": osi_layer,

        "confidence": confidence,

        "evidence": evidence,

        "next_command": next_command,

        "fix_steps": fix_steps
    }


    return diagnosis


# =========================================================
# OPENAI DIAGNOSIS
# =========================================================

def run_ai_diagnosis(
    diagnostic_input,
    prompt
):
    """
    Send troubleshooting case to the OpenAI
    Responses API.

    Requires:
        OPENAI_API_KEY

    Optional:
        NETSAGE_MODEL
    """

    api_key = os.getenv("GROQ_API_KEY")
    


    if not api_key:

        return None


    # Model can be changed without editing code
    model="llama-3.3-70b-versatile"
    


    try:

        from openai import OpenAI


        client = OpenAI(
        api_key=api_key,
        base_url="https://api.groq.com/openai/v1"
        )


        user_input = f"""
Diagnose the following Cisco-style networking
troubleshooting case.

Use ONLY the evidence supplied below.

Do not assume missing information.

Do not invent commands, IP addresses,
VLAN IDs, interfaces, routes, ACL numbers,
or configuration states.

{diagnostic_input}
"""


        response = client.responses.create(

            model=model,

            instructions=prompt,

            input=user_input,

            text={
                "format": {
                    "type": "json_object",

                    "name": "network_diagnosis",

                    "strict": True,

                    "schema": {

                        "type": "object",

                        "properties": {

                            "root_cause": {
                                "type": "string"
                            },

                            "osi_layer": {
                                "type": "string"
                            },

                            "confidence": {
                                "type": "string",

                                "enum": [
                                    "Low",
                                    "Medium",
                                    "High"
                                ]
                            },

                            "evidence": {

                                "type": "array",

                                "items": {
                                    "type": "string"
                                }
                            },

                            "next_command": {
                                "type": "string"
                            },

                            "fix_steps": {

                                "type": "array",

                                "items": {
                                    "type": "string"
                                }
                            }
                        },

                        "required": [
                            "root_cause",
                            "osi_layer",
                            "confidence",
                            "evidence",
                            "next_command",
                            "fix_steps"
                        ],

                        "additionalProperties": False
                    }
                }
            }
        )


        # Convert model output into Python dictionary
        return json.loads(
            response.output_text
        )


    except Exception as error:

        print(
            f"\nAI request failed: {error}"
        )

        return None


# =========================================================
# MAIN DIAGNOSIS PIPELINE
# =========================================================

def diagnose_case(case):
    """
    Complete NetSage AI diagnosis pipeline.
    """

    # -----------------------------------------------------
    # Step 1 - Deterministic checker
    # -----------------------------------------------------

    checker_result = check_case(
        case
    )


    # -----------------------------------------------------
    # Step 2 - Load prompt
    # -----------------------------------------------------

    prompt = load_prompt()


    # -----------------------------------------------------
    # Step 3 - Build safe AI input
    # -----------------------------------------------------

    diagnostic_input = (
        build_diagnostic_input(
            case,
            checker_result
        )
    )


    # -----------------------------------------------------
    # Step 4 - AI diagnosis
    # -----------------------------------------------------

    ai_diagnosis = run_ai_diagnosis(
        diagnostic_input,
        prompt
    )


    # -----------------------------------------------------
    # Step 5 - Fallback
    # -----------------------------------------------------

    if ai_diagnosis is None:

        ai_diagnosis = (
            create_demo_diagnosis(
                case,
                checker_result
            )
        )

        source = "DEMO_MODE"

    else:

        source = "AI_MODEL"


    # -----------------------------------------------------
    # Final result
    # -----------------------------------------------------

    return {

        "case_id": case.get(
            "case_id"
        ),

        "checker": checker_result,

        "diagnosis": ai_diagnosis,

        "source": source
    }


# =========================================================
# DISPLAY RESULT
# =========================================================

def display_diagnosis(
    result
):

    print(
        "\n"
        + "=" * 65
    )

    print(
        "NETSAGE AI - DIAGNOSTIC ENGINE"
    )

    print(
        "=" * 65
    )


    print(
        f"Case ID : {result['case_id']}"
    )


    print(
        f"Source  : {result['source']}"
    )


    print(
        "\nChecker Result:"
    )

    print(
        result["checker"]["status"]
    )


    if result["checker"]["findings"]:

        for finding in result[
            "checker"
        ]["findings"]:

            print(
                f"  → {finding}"
            )


    print(
        "\nAI Diagnosis:"
    )


    diagnosis = result[
        "diagnosis"
    ]


    print(
        f"\nRoot Cause:\n"
        f"{diagnosis['root_cause']}"
    )


    print(
        f"\nOSI Layer:\n"
        f"{diagnosis['osi_layer']}"
    )


    print(
        f"\nConfidence:\n"
        f"{diagnosis['confidence']}"
    )


    print(
        "\nEvidence:"
    )


    for evidence in diagnosis[
        "evidence"
    ]:

        print(
            f"  → {evidence}"
        )


    print(
        f"\nNext Command:\n"
        f"{diagnosis['next_command']}"
    )


    print(
        "\nFix Steps:"
    )


    for number, step in enumerate(
        diagnosis["fix_steps"],
        start=1
    ):

        print(
            f"  {number}. {step}"
        )


    print(
        "\n"
        + "=" * 65
    )


# =========================================================
# TEST ENGINE
# =========================================================

if __name__ == "__main__":

    print(
        "=" * 65
    )

    print(
        "NETSAGE AI - ENGINE TEST"
    )

    print(
        "=" * 65
    )


    df = load_cases()


    print(
        f"\nCases Loaded: {len(df)}"
    )


    case = df.iloc[
        0
    ].to_dict()


    result = diagnose_case(
        case
    )


    display_diagnosis(
        result
    )