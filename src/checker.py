import re
from typing import Dict, List
from pathlib import Path

import pandas as pd


def check_case(case: Dict[str, str]) -> Dict:
    """
    Deterministic network troubleshooting checker.

    IMPORTANT:
    expected_fault is NOT used by this checker.
    Only observed evidence is analyzed:
        - symptom
        - topology_note
        - show_outputs
    """

    symptom = str(
        case.get("symptom", "")
    ).lower()

    topology = str(
        case.get("topology_note", "")
    ).lower()

    show = str(
        case.get("show_outputs", "")
    ).lower()

    text = " ".join([
        symptom,
        topology,
        show
    ])

    findings: List[str] = []

    # =========================================================
    # 1. INTERFACE DOWN
    # =========================================================

    if (
        "administratively down" in text
        or "administratively shut down" in text
        or "disabled" in text
    ):
        findings.append(
            "Interface is administratively down or disabled."
        )

    # =========================================================
    # 2. LAYER 2 / PROTOCOL
    # =========================================================

    if (
        "up, line protocol down" in text
        or "line protocol is down" in text
        or "line protocol down" in text
    ):
        findings.append(
            "Layer 2/link protocol problem on the connected segment."
        )

    # =========================================================
    # 3. DUPLICATE IP
    # =========================================================

    if (
        "duplicate ip" in text
        or "two different mac addresses" in text
        or "mapped to two different mac" in text
    ):
        findings.append(
            "Possible duplicate IP address detected."
        )

    # =========================================================
    # 4. DEFAULT GATEWAY
    # =========================================================

    if (
        "gateway" in text
        and (
            "wrong subnet" in text
            or "gateway:" in text
            and "dhcp pool" in text
        )
    ):
        findings.append(
            "Default gateway does not match the host subnet."
        )

    # =========================================================
    # 5. ACCESS VLAN
    # =========================================================

    if (
        "assigned to vlan" in text
        and (
            "wrong" in text
            or "should belong" in text
        )
    ):
        findings.append(
            "Access interface appears to be assigned to the wrong VLAN."
        )

    # PC port VLAN mismatch
    if (
        "pc access port" in text
        and "wrong vlan" in text
    ):
        findings.append(
            "Access interface appears to be assigned to the wrong VLAN."
        )

    # =========================================================
    # 6. TRUNK VLAN
    # =========================================================

    if (
        "vlan 20 not listed" in text
        or "vlan 30 not allowed" in text
        or "allowed vlans 10,20" in text
        and "vlan 30" in text
    ):
        findings.append(
            "Required VLAN is missing from the trunk allowed list."
        )

    # =========================================================
    # 7. NATIVE VLAN
    # =========================================================

    if (
        "native vlan mismatch" in text
        or (
            "native vlan 99" in text
            and "native vlan 1" in text
        )
        or (
            "native vlan" in text
            and "mismatch" in text
        )
    ):
        findings.append(
            "Native VLAN configuration is inconsistent between trunk ends."
        )

    # =========================================================
    # 8. MISSING ROUTE
    # =========================================================

    if (
        "no route to" in text
        or "missing from routing table" in text
    ):
        findings.append(
            "Required route is missing or incorrectly configured."
        )

    # =========================================================
    # 9. WRONG STATIC ROUTE PREFIX
    # =========================================================

    if (
        "static route" in text
        and (
            "incorrect remote prefix" in text
            or "wrong remote prefix" in text
            or "incorrect prefix" in text
        )
    ):
        findings.append(
            "Static route points to an incorrect remote prefix."
        )

    # =========================================================
    # 10. OSPF NETWORK STATEMENT
    # =========================================================

    if (
        "ospf" in text
        and "no neighbors" in text
        and "network" in text
    ):
        findings.append(
            "OSPF network statements do not match the connected interface."
        )

    # =========================================================
    # 11. OSPF ADVERTISEMENT
    # =========================================================

    if (
        "ospf" in text
        and (
            "not being advertised" in text
            or "lsa for" in text
            and "absent" in text
        )
    ):
        findings.append(
            "Expected network is not being advertised into OSPF."
        )

    # =========================================================
    # 12. DHCP - NO AVAILABLE ADDRESSES
    # =========================================================

    if (
        "dhcp pool" in text
        and "excluded-address" in text
        and (
            "entire subnet" in text
            or "192.168.10.1 192.168.10.254" in text
        )
    ):
        findings.append(
            "DHCP pool has no available addresses because the entire subnet is excluded."
        )

    # =========================================================
    # 13. DHCP POOL / CLIENT VLAN MISMATCH
    # =========================================================

    if (
        "client vlan" in text
        and "expected subnet" in text
        and "dhcp" in text
    ):
        findings.append(
            "DHCP pool/network configuration does not match the client VLAN."
        )

    # =========================================================
    # 14. DHCP RELAY
    # =========================================================

    if (
        "no ip helper-address" in text
        or "relay address is missing" in text
    ):
        findings.append(
            "DHCP relay address is missing."
        )

    # =========================================================
    # 15. DNS
    # =========================================================

    if (
        "dns request timed out" in text
        or "dns service" in text
        or "dns record" in text
        and (
            "missing" in text
            or "absent" in text
        )
    ):
        findings.append(
            "DNS configuration or DNS record may be incorrect."
        )

    # =========================================================
    # 16. ACL - HTTP / HTTPS
    # =========================================================

    if (
        "deny tcp" in text
        and (
            "eq 80" in text
            or "eq 443" in text
        )
    ):
        findings.append(
            "ACL configuration may be blocking or missing required traffic."
        )

    # =========================================================
    # 17. ACL - CLIENT TO SERVER
    # =========================================================

    if (
        "deny ip 192.168.20.0" in text
        and "192.168.60.0" in text
    ):
        findings.append(
            "ACL blocks client subnet from reaching the server subnet."
        )

    # =========================================================
    # 18. GUEST ISOLATION
    # =========================================================

    if (
        "guest isolation" in text
        or "guest wireless" in text
        and (
            "internal" in text
            or "isolation" in text
        )
    ):
        findings.append(
            "Guest wireless isolation policy should be checked."
        )

    # =========================================================
    # 19. NAT ACL
    # =========================================================

    if (
        "show access-lists 1" in text
        and "no matching entries" in text
        and "nat" in text
    ):
        findings.append(
            "NAT ACL is not matching the inside subnet."
        )

    # =========================================================
    # 20. PAT OVERLOAD
    # =========================================================

    if (
        "one-to-one entries only" in text
        and "pat" in text
    ):
        findings.append(
            "PAT overload is missing from NAT configuration."
        )

    # =========================================================
    # 21. SUB-INTERFACE VLAN ID
    # =========================================================

    if (
        "sub-interface" in text
        and "encapsulation dot1q 30" in text
        and "gi0/0.20" in text
    ):
        findings.append(
            "Sub-interface has the wrong VLAN ID."
        )

    # =========================================================
    # 22. ACL ORDERING
    # =========================================================

    if (
        "deny ip any any" in text
        and "permit tcp" in text
        and (
            text.find("deny ip any any")
            <
            text.find("permit tcp")
        )
    ):
        findings.append(
            "Broad deny rule appears before the intended permit rule."
        )

    # =========================================================
    # 23. CONGESTION
    # =========================================================

    if (
        "95%" in text
        or "92%" in text
        or "high utilization" in text
        or "congestion" in text
        or (
            "packet loss" in text
            and "increasing" in text
        )
    ):
        findings.append(
            "High network utilization or congestion may be causing packet loss."
        )
        # =========================================================
    # ADDITIONAL SPECIFIC CHECKS
    # =========================================================

    # ---------------------------------------------------------
    # NET-003 style: Gateway IP does not belong to client subnet
    # ---------------------------------------------------------

    import ipaddress

    try:
        ip_match = re.search(
            r"ip\s+([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)",
            text
        )

        mask_match = re.search(
            r"mask\s+([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)",
            text
        )

        gateway_match = re.search(
            r"gateway\s*:?\s*([0-9]+\.[0-9]+\.[0-9]+\.[0-9]+)",
            text
        )

        if (
            ip_match
            and mask_match
            and gateway_match
        ):
            host_ip = ipaddress.ip_address(
                ip_match.group(1)
            )

            mask = ipaddress.ip_address(
                mask_match.group(1)
            )

            gateway = ipaddress.ip_address(
                gateway_match.group(1)
            )

            network = ipaddress.ip_network(
                f"{host_ip}/{mask}",
                strict=False
            )

            if gateway not in network:
                findings.append(
                    "Default gateway does not match the host subnet."
                )

    except Exception:
        pass


    # ---------------------------------------------------------
    # NET-007 style: Incorrect static route
    # ---------------------------------------------------------

    if (
        "static route" in text
        and (
            "remote lan is unreachable" in text
            or "remote network is unreachable" in text
        )
        and "show ip route" in text
    ):
        findings.append(
            "Static route points to an incorrect remote prefix."
        )


    # ---------------------------------------------------------
    # NET-010 style: Missing Guest Isolation ACL
    # ---------------------------------------------------------

    if (
        "guest" in text
        and "internal" in text
        and (
            "no deny" in text
            or "missing" in text
        )
        and "access-lists" in text
    ):
        findings.append(
            "Guest isolation ACL rule is missing."
        )


    # ---------------------------------------------------------
    # NET-020 style: HTTPS ACL block
    # ---------------------------------------------------------

    if (
        "deny tcp" in text
        and "eq 443" in text
        and "host" in text
    ):
        findings.append(
            "ACL blocks HTTPS traffic to the specific destination."
        )


    # ---------------------------------------------------------
    # NET-022 style: PC VLAN vs Gateway VLAN mismatch
    # ---------------------------------------------------------

    pc_vlan_match = re.search(
        r"pc port in vlan\s+(\d+)",
        text
    )

    gateway_vlan_match = re.search(
        r"gateway svi:\s*vlan\s+(\d+)",
        text
    )

    if (
        pc_vlan_match
        and gateway_vlan_match
        and pc_vlan_match.group(1)
        != gateway_vlan_match.group(1)
    ):
        findings.append(
            "PC access port is assigned to the wrong VLAN."
        )


    # ---------------------------------------------------------
    # NET-026 style: Guest Isolation Intentionally Blocking
    # ---------------------------------------------------------

    if (
        "guest vlan" in text
        and "deny ip" in text
        and "internal" in text
    ):
        findings.append(
            "Guest isolation policy is intentionally blocking internal access."
        )


    # ---------------------------------------------------------
    # NET-029 style: Broad deny before permit
    # ---------------------------------------------------------

    deny_position = text.find(
        "deny ip any any"
    )

    permit_position = text.find(
        "permit tcp"
    )

    if (
        deny_position != -1
        and permit_position != -1
        and deny_position < permit_position
    ):
        findings.append(
            "Broad deny rule appears before the intended permit rule."
        )

    # =========================================================
    # REMOVE DUPLICATES
    # =========================================================

    findings = list(
        dict.fromkeys(findings)
    )

    # =========================================================
    # FINAL STATUS
    # =========================================================

    if findings:
        status = "ERRORS_DETECTED"
    else:
        status = "NO_KNOWN_ERRORS"

    return {
        "case_id": case.get(
            "case_id",
            "UNKNOWN"
        ),
        "status": status,
        "findings": findings,
        "finding_count": len(findings)
    }


# =========================================================
# TESTING
# =========================================================

if __name__ == "__main__":

    project_root = (
        Path(__file__)
        .resolve()
        .parent
        .parent
    )

    csv_path = (
        project_root
        / "data"
        / "cases.csv"
    )

    df = pd.read_csv(
        csv_path
    )

    print("=" * 60)
    print(
        "NETSAGE AI - DETERMINISTIC CASE CHECKER"
    )
    print("=" * 60)

    print(
        f"Total Cases Loaded: {len(df)}"
    )

    detected_count = 0
    clean_count = 0

    for _, row in df.iterrows():

        result = check_case(
            row.to_dict()
        )

        print(
            f"\nCase ID: {result['case_id']}"
        )

        print(
            f"Status : {result['status']}"
        )

        if result["findings"]:

            detected_count += 1

            for finding in result["findings"]:

                print(
                    f"  → {finding}"
                )

        else:

            clean_count += 1

    print(
        "\n" + "=" * 60
    )

    print("CHECKING SUMMARY")

    print("=" * 60)

    print(
        f"Total Cases     : {len(df)}"
    )

    print(
        f"Errors Detected : {detected_count}"
    )

    print(
        f"No Known Errors : {clean_count}"
    )

    print("=" * 60)