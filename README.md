# Securing Network Using Blockchain (Cisco Packet Tracer + Python PoC)

This package gives you a working **proof-of-concept**:
- **Packet Tracer topology** (you will build using the CLI configs below)
- **Python "Blockchain Verifier" API** (simulates on-chain checks)
- **Captive Portal HTML** to host on the Packet Tracer Web Server
- **Demo flow** to switch a user from **Quarantine VLAN (10)** to **Secure VLAN (20)** after blockchain verification

> Note: Packet Tracer cannot run blockchain nodes. We simulate a blockchain-backed verifier off-box and reflect the decision inside Packet Tracer by changing VLAN/ACL (manually for the demo).

---

## 1) Network Design (build in Packet Tracer)

**Devices**
- 1× Router (R1)
- 1× Layer-2 Switch (S1)
- 1× Server (SRV-Auth) → Web Server (captive portal) + DNS (optional)
- 1× PC (PC-User) → starts in **VLAN 10 (Quarantine)**
- (Optional) 1× Server outside PT (your laptop) runs Python verifier (`app.py`)

**VLANs**
- VLAN 10: *Quarantine (Guest)* — only allowed to reach SRV-Auth (captive portal)
- VLAN 20: *Secure* — full intranet/Internet access

**IP Plan (example)**
- R1 G0/0.10 (SVI or router-on-a-stick): 10.10.10.1/24
- R1 G0/0.20 (SVI or router-on-a-stick): 10.10.20.1/24
- SRV-Auth: 10.10.10.10 (in VLAN 10)
- PC-User: DHCP from 10.10.10.0/24 initially

---

## 2) Router R1: Inter-VLAN + DHCP + Walled Garden ACL

Enter these on **R1** (adapt interface names if needed).

```
conf t
!
interface g0/0
 no shutdown
!
interface g0/0.10
 encapsulation dot1Q 10
 ip address 10.10.10.1 255.255.255.0
!
interface g0/0.20
 encapsulation dot1Q 20
 ip address 10.10.20.1 255.255.255.0
!
ip dhcp pool VLAN10
 network 10.10.10.0 255.255.255.0
 default-router 10.10.10.1
 dns-server 10.10.10.10
!
ip dhcp pool VLAN20
 network 10.10.20.0 255.255.255.0
 default-router 10.10.20.1
 dns-server 10.10.10.10
!
ip access-list extended WALL_GARDEN_V10
 remark Permit Quarantine VLAN to only reach Auth Server + DNS
 permit ip host 10.10.10.10 10.10.10.0 0.0.0.255
 permit icmp any any echo-reply
 deny   ip 10.10.10.0 0.0.0.255 any log
!
interface g0/0.10
 ip access-group WALL_GARDEN_V10 in
!
end
wr
```

> For the demo, traffic from VLAN 10 can only reach **10.10.10.10 (SRV-Auth)**. After verification, you will move the user port from VLAN 10 to VLAN 20 on S1 (simulating policy update driven by the blockchain check).

---

## 3) Switch S1: VLANs + Default Quarantine

```
conf t
vlan 10
 name QUARANTINE
vlan 20
 name SECURE
!
interface range f0/1 - 12
 switchport mode access
 switchport access vlan 10
 spanning-tree portfast
!
interface f0/24
 description trunk-to-R1
 switchport trunk encapsulation dot1q
 switchport mode trunk
 switchport trunk allowed vlan 10,20
!
end
wr
```

**Move a verified user to Secure VLAN (manual demo step):**
```
conf t
interface f0/5
 description PC-User
 switchport access vlan 20
end
wr
```

---

## 4) Captive Portal (host this HTML on SRV-Auth)

Open the Packet Tracer **Server → Services → HTTP → Upload** and drop `portal/index.html` (below). The user visits `http://10.10.10.10` from VLAN 10, enters their **Device MAC** and **Token** (issued by verifier). This is a *static* page for the demo; the actual decision happens off-box.

**Files to upload to the PT Web Server:**
- `portal/index.html`
- `portal/style.css` (optional)

---

## 5) Python "Blockchain Verifier" (off-box simulation)

Run on your laptop:
```
pip install flask
python app.py
```

**Flow**
1. Admin pre-enrolls allowed devices (MAC + owner) using `/enroll`.
2. User requests a **one-time token** with `/issue_token?mac=<mac>`.
3. The portal instructs the user to paste this token into the form.
4. Admin (or your script) confirms `/verify` to approve, then you switch the port to VLAN 20 in S1.

This simulates a blockchain-backed check by storing/reading from an **immutable-like ledger** (`ledger.json`). You can replace the in-file ledger with a real smart contract; a sample Solidity contract is provided in `SmartContract.sol`.

---

## 6) Demo Script (step-by-step)

1. Build the topology and apply R1/S1 configs.
2. Put **SRV-Auth** into VLAN 10 with IP `10.10.10.10`.
3. From **PC-User** (VLAN 10), browse to `http://10.10.10.10` – only the portal loads (walled garden).
4. On your laptop, run `python app.py`.
5. **Enroll device**: `POST /enroll` with JSON `{"mac":"AA:BB:CC:DD:EE:FF","owner":"Manan"}` (see examples below).
6. **Issue token**: `GET /issue_token?mac=AA:BB:CC:DD:EE:FF` → copy token.
7. Paste token+MAC into the portal (for demo, it's a static page; show that user has the token).
8. **Verify**: `POST /verify` with JSON `{"mac":"AA:BB:CC:DD:EE:FF","token":"<from step 6>"}` → response `approved:true`.
9. On **S1**, switch the user's port to VLAN 20 (commands above). Show new DHCP IP `10.10.20.x` and full access.
10. Try ping/HTTP to other subnets/services to prove elevated access.

---

## 7) API Quick-Start (curl)

```
# 1) Enroll device
curl -X POST http://127.0.0.1:5000/enroll -H "Content-Type: application/json"  -d '{"mac":"AA:BB:CC:DD:EE:FF","owner":"Manan"}'

# 2) Issue token
curl "http://127.0.0.1:5000/issue_token?mac=AA:BB:CC:DD:EE:FF"

# 3) Verify
curl -X POST http://127.0.0.1:5000/verify -H "Content-Type: application/json"  -d '{"mac":"AA:BB:CC:DD:EE:FF","token":"<token_from_step_2>"}'
```

---

## 8) Replace the Sim with a Real Contract (optional)

`SmartContract.sol` shows a minimal contract that stores allowed device hashes and emits events on verify. You can deploy it on a local chain (Ganache/Anvil) and replace `ledger.json` reads with `web3.py` calls.

---

## 9) Security Notes (what to say in report/viva)

- **Decentralization**: Device/identity proofs live on-chain → no single point of compromise.
- **Immutability**: Access decisions & logs are tamper-evident.
- **Privacy**: Store **hashes** of MAC/public keys instead of raw identifiers.
- **MFA**: Tokens can be ephemeral (time-bound, one-time use).
- **Zero Trust**: Default deny in VLAN 10; explicit promotion to VLAN 20 after verification.

Good luck on the demo! ✨
