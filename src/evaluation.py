import sys
from pathlib import Path

import pandas as pd


# =========================================================
# PROJECT PATH
# =========================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SRC_PATH = PROJECT_ROOT / "src"
DATA_PATH = PROJECT_ROOT / "data" / "cases.csv"
DOCS_PATH = PROJECT_ROOT / "docs"

RESULT_PATH = DOCS_PATH / "evaluation_results.csv"
SUMMARY_PATH = DOCS_PATH / "evaluation_summary.md"


if str(SRC_PATH) not in sys.path:
    sys.path.append(str(SRC_PATH))


from checker import check_case


# =========================================================
# LOAD DATA
# =========================================================

def load_cases():
    return pd.read_csv(DATA_PATH)


# =========================================================
# FAULT CATEGORY
# =========================================================

def get_fault_category(text):

    if pd.isna(text):
        return ""

    text = str(text).lower()

    # Specific categories first
    if "duplicate ip" in text:
        return "DUPLICATE_IP"

    if "congestion" in text or "utilization" in text:
        return "CONGESTION"

    if "dhcp" in text:
        return "DHCP"

    if "dns" in text:
        return "DNS"

    if "ospf" in text:
        return "OSPF"

    if "nat" in text or "pat" in text:
        return "NAT"

    if "acl" in text:
        return "ACL"

    if "gateway" in text:
        return "GATEWAY"

    if "route" in text or "routing" in text:
        return "ROUTING"

    if "vlan" in text or "trunk" in text:
        return "VLAN"

    if "guest" in text or "wireless" in text:
        return "WIRELESS"

    if (
        "layer 2" in text
        or "link" in text
        or "protocol" in text
    ):
        return "LINK"

    if (
        "interface" in text
        or "administratively down" in text
        or "shutdown" in text
    ):
        return "INTERFACE"

    return ""


# =========================================================
# CHECK WHETHER FINDING MATCHES EXPECTED FAULT
# =========================================================

def finding_matches(expected_fault, findings):
    """
    Compare expected fault with deterministic checker findings.

    Uses specific fault patterns first, then broader categories.
    """

    if pd.isna(expected_fault):
        return False

    expected = str(
        expected_fault
    ).lower().strip()


    # =========================================================
    # EXACT / SPECIFIC FAULT PATTERNS
    # =========================================================

    specific_patterns = {
        # Access interface shutdown
        "administratively shut down": [
            "administratively down",
            "administratively shut down",
            "interface is administratively down",
        ],

        # Duplicate IP
        "duplicate ip address": [
            "duplicate ip address detected",
            "possible duplicate ip address detected",
        ],

        # Interface down
        "administratively down": [
            "administratively down",
            "administratively shut down",
            "interface is administratively down",
        ],

        # Broad ACL deny ordering
        "broad deny rule": [
            "broad deny rule appears before",
            "deny rule appears before",
        ],

        # Static route
        "incorrect remote prefix": [
            "incorrect remote prefix",
            "wrong remote prefix",
        ],

        # NAT ACL
        "nat acl": [
            "nat acl is not matching",
        ],

        # PAT
        "pat overload": [
            "pat overload is missing",
        ],

        # DHCP
        "dhcp pool": [
            "dhcp pool has no available addresses",
            "dhcp pool/network configuration",
        ],

        # OSPF
        "ospf network": [
            "ospf network statements",
        ],

        # OSPF advertisement
        "advertised into ospf": [
            "expected network is not being advertised",
        ],

        # HTTPS
        "https traffic": [
            "acl blocks https traffic",
        ],

        # Guest isolation
        "guest isolation acl": [
            "guest isolation acl rule is missing",
        ],

        # Guest blocking
        "guest isolation policy": [
            "guest isolation policy is intentionally blocking",
        ],

        # VLAN
        "wrong vlan": [
            "assigned to the wrong vlan",
        ],
    }


    # =========================================================
    # SPECIFIC PATTERN MATCH
    # =========================================================

    for expected_pattern, detected_patterns in specific_patterns.items():

        if expected_pattern in expected:

            for finding in findings:

                detected = str(
                    finding
                ).lower()

                for pattern in detected_patterns:

                    if pattern in detected:
                        return True


    # =========================================================
    # DIRECT TEXT MATCH
    # =========================================================

    for finding in findings:

        detected = str(
            finding
        ).lower().strip()

        if expected in detected:
            return True

        if detected in expected:
            return True


    # =========================================================
    # GENERAL CATEGORY MATCH
    # =========================================================

    def category(text):

        # More specific categories first

        if (
            "administratively down" in text
            or "interface down" in text
            or "shutdown" in text
        ):
            return "INTERFACE"

        if (
            "broad deny" in text
            or "deny rule appears before" in text
            or "acl" in text
        ):
            return "ACL"

        if "ospf" in text:
            return "OSPF"

        if "dhcp" in text:
            return "DHCP"

        if "dns" in text:
            return "DNS"

        if (
            "nat" in text
            or "pat" in text
        ):
            return "NAT"

        if "gateway" in text:
            return "GATEWAY"

        if (
            "route" in text
            or "routing" in text
        ):
            return "ROUTING"

        if (
            "vlan" in text
            or "trunk" in text
        ):
            return "VLAN"

        if (
            "guest" in text
            or "wireless" in text
        ):
            return "WIRELESS"

        if (
            "congestion" in text
            or "utilization" in text
            or "packet loss" in text
        ):
            return "CONGESTION"

        if (
            "layer 2" in text
            or "link" in text
            or "protocol" in text
        ):
            return "LINK"

        return ""


    expected_category = category(
        expected
    )


    if not expected_category:
        return False


    for finding in findings:

        detected_category = category(
            str(finding).lower()
        )

        if detected_category == expected_category:
            return True


    return False

# =========================================================
# EVALUATE ONE CASE
# =========================================================

def evaluate_case(case):

    checker_result = check_case(case)

    expected_fault = case.get(
        "expected_fault",
        ""
    )

    findings = checker_result.get(
        "findings",
        []
    )

    correct = finding_matches(
        expected_fault,
        findings
    )

    if correct:
        result = "CORRECT"
    else:
        result = "INCORRECT"

    return {
        "case_id": case.get(
            "case_id"
        ),

        "expected_fault": expected_fault,

        "detected_findings": " | ".join(
            findings
        ),

        "checker_status": checker_result.get(
            "status"
        ),

        "result": result
    }


# =========================================================
# RUN EVALUATION
# =========================================================

def run_evaluation():

    print("=" * 70)

    print(
        "NETSAGE AI - DETERMINISTIC CHECKER EVALUATION"
    )

    print("=" * 70)

    df = load_cases()

    print(
        f"\nTotal Cases: {len(df)}"
    )

    results = []

    for _, row in df.iterrows():

        case = row.to_dict()

        result = evaluate_case(case)

        results.append(result)

        print(
            f"\n{result['case_id']}"
        )

        print(
            f"Expected: "
            f"{result['expected_fault']}"
        )

        print(
            f"Detected: "
            f"{result['detected_findings']}"
        )

        print(
            f"Result: "
            f"{result['result']}"
        )


    results_df = pd.DataFrame(results)


    # =====================================================
    # SUMMARY
    # =====================================================

    total_cases = len(results_df)

    correct_cases = len(
        results_df[
            results_df["result"] == "CORRECT"
        ]
    )

    incorrect_cases = len(
        results_df[
            results_df["result"] == "INCORRECT"
        ]
    )


    if total_cases > 0:

        accuracy = (
            correct_cases
            / total_cases
        ) * 100

    else:

        accuracy = 0


    # =====================================================
    # SAVE CSV
    # =====================================================

    DOCS_PATH.mkdir(
        parents=True,
        exist_ok=True
    )

    results_df.to_csv(
        RESULT_PATH,
        index=False
    )


    # =====================================================
    # SAVE SUMMARY
    # =====================================================

    summary = f"""# NetSage AI - Evaluation Summary

## Deterministic Checker Evaluation

| Metric | Value |
|---|---:|
| Total Cases | {total_cases} |
| Correct Cases | {correct_cases} |
| Incorrect Cases | {incorrect_cases} |
| Accuracy | {accuracy:.2f}% |

## Method

Each troubleshooting case was passed through
the deterministic checker.

The detected findings were compared with the
expected fault category.

This measures deterministic checker performance,
not live AI model accuracy.

## AI Limitation

The live AI model could not be evaluated because
the current API account has insufficient quota.
Therefore, the application uses DEMO_MODE when
the AI API is unavailable.
"""


    with open(
        SUMMARY_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        file.write(summary)


    # =====================================================
    # FINAL OUTPUT
    # =====================================================

    print(
        "\n" + "=" * 70
    )

    print(
        "EVALUATION SUMMARY"
    )

    print(
        "=" * 70
    )

    print(
        f"Total Cases     : {total_cases}"
    )

    print(
        f"Correct Cases   : {correct_cases}"
    )

    print(
        f"Incorrect Cases : {incorrect_cases}"
    )

    print(
        f"Accuracy        : {accuracy:.2f}%"
    )

    print(
        "=" * 70
    )

    print(
        "\nResults saved to:"
    )

    print(
        RESULT_PATH
    )

    print(
        SUMMARY_PATH
    )


# =========================================================
# MAIN
# =========================================================

if __name__ == "__main__":

    run_evaluation()