// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract DeviceRegistry {
    address public owner;
    mapping(bytes32 => bool) public allowed;
    event Enrolled(bytes32 indexed deviceHash, address indexed by);
    event Verified(bytes32 indexed deviceHash, bool approved, uint256 ts);

    constructor(){ owner = msg.sender; }

    modifier onlyOwner(){ require(msg.sender == owner, "not owner"); _; }

    function enroll(bytes32 deviceHash) external onlyOwner {
        allowed[deviceHash] = true;
        emit Enrolled(deviceHash, msg.sender);
    }

    function verify(bytes32 deviceHash) external returns (bool){
        bool ok = allowed[deviceHash];
        emit Verified(deviceHash, ok, block.timestamp);
        return ok;
    }

    // helper to hash MAC on-chain (MAC must be uppercase ASCII)
    function hashMac(string memory mac) external pure returns (bytes32){
        return keccak256(abi.encodePacked(mac));
    }
}
