# Securing Network Using Blockchain (Packet Tracer + Python Verifier)

## Abstract
We propose an additional security layer for enterprise access control by using a blockchain-backed verifier to authorize devices before granting them full network access. In our Packet Tracer prototype, unverified devices land in a Quarantine VLAN with only captive-portal access. After blockchain verification, the port is moved to a Secure VLAN that provides broader network reachability. This demonstrates decentralized trust, tamper-evident logging, and a zero-trust posture.

## Problem Statement
Centralized access control and logs can be tampered with or become single points of failure. Traditional MAC ACLs or passwords are spoofable and lack immutable audit trails.

## Proposed Solution
- **Blockchain Verifier** stores hashes of allowed device identifiers and emits immutable logs for each verification.
- **Quarantine VLAN (10)**: Walled garden allowing only captive portal.
- **Secure VLAN (20)**: Granted after successful verification.
- **Promotion Flow**: Device enroll → receive one-time token → verify → switch port promotion.

## Design
- R1: Router-on-a-stick for VLAN 10/20, DHCP pools, ACL for walled garden.
- S1: Access ports default to VLAN 10; trunk to R1 on F0/24.
- SRV-Auth: Web server hosting captive portal (`portal/`).
- Off-box Verifier: Python Flask app simulating on-chain read/write (can be replaced by Solidity contract).

## Security Properties
- **Decentralization**: No single database to compromise.
- **Immutability**: Verification and enrollment events are append-only.
- **Privacy**: Store only hashes of device IDs.
- **Ephemeral Tokens**: Time-bound one-time tokens limit replay risk.
- **Zero Trust**: Default deny; explicit promotion after proof.

## Implementation
- Packet Tracer 8.x, Cisco IOS-like configs (see `configs/`).
- Flask API (`app.py`), JSON ledger (`ledger.json`), and sample Solidity contract (`SmartContract.sol`).

## Evaluation (Demo)
- Without verification: user can only reach captive portal.
- With verification: port promotion → DHCP changes to Secure VLAN subnet → access expands.
- Logs show enroll/issue/verify events for audit.

## Limitations
- Packet Tracer cannot run blockchain nodes; verifier is simulated off-box.
- Manual port promotion shown; can be automated via Netmiko/Ansible on real gear.
- MAC can be spoofed; use certificates or 802.1X in a real deployment, store cert/public key hashes on-chain.

## Future Work
- Replace JSON ledger with smart contract via web3.py.
- Integrate 802.1X + EAP-TLS with on-chain cert revocation list.
- Automate network policy updates via controller (SDN) or APIs.
