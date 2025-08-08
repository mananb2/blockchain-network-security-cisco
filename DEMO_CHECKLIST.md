# Demo Checklist (Quick)

1) **Build topology**: R1 ↔ S1 (F0/24 trunk), SRV-Auth (VLAN 10), PC-User (VLAN 10).
2) **Paste configs**:
   - On R1: paste `configs/router_R1.txt`
   - On S1: paste `configs/switch_S1.txt`
3) **Server setup**:
   - Set SRV-Auth IP to 10.10.10.10/24, GW 10.10.10.1
   - Services → HTTP → upload `portal/index.html` and `portal/style.css`
4) **PC-User**:
   - DHCP → should get 10.10.10.x
   - Test: can open `http://10.10.10.10` only (walled garden)
5) **Run verifier** (on your laptop):
   - `pip install flask`
   - `python app.py`
   - `POST /enroll` → add MAC of PC-User (use any MAC shown in PT)
   - `GET /issue_token?mac=...` → copy token
   - `POST /verify` with the token → should return `approved:true`
6) **Promote port**:
   - On S1: `int f0/5` (or whichever), `switchport access vlan 20`, `wr`
   - PC-User renews DHCP → now 10.10.20.x and has full access
