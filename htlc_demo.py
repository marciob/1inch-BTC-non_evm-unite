#!/usr/bin/env python3
# non_evm/htlc_demo.py

from hashlib       import sha256
from bitcoin       import SelectParams
from bitcoin.core  import x
from bitcoin.core.script import (
    CScript,
    OP_SHA256, OP_EQUAL, OP_IF, OP_CHECKSIG,
    OP_ELSE, OP_CHECKLOCKTIMEVERIFY, OP_DROP, OP_ENDIF,
)
from bitcoin.wallet import P2WSHBitcoinAddress

# — use test-net parameters —
SelectParams('testnet')

# ─── HTLC parameters ──────────────────────────────────────────────

# 1) Preimage / hashlock
PREIMAGE = b'\xDE\xAD\xBE\xEF'
HASHLOCK = sha256(PREIMAGE).digest()

# 2) refund timeout (must match your Vault timelock in seconds)
REFUND = 60 * 60 * 12  # 12 hours

# ─── Build the P2WSH HTLC script ─────────────────────────────────

def p2wsh_script(pub_sender: bytes, pub_receiver: bytes) -> CScript:
    """
    script:
      if sha256(preimage) == hashlock:
        <receiver pubkey> OP_CHECKSIG
      else:
        <refund height/time> OP_CHECKLOCKTIMEVERIFY OP_DROP
        <sender pubkey>   OP_CHECKSIG
      endif
    """
    return CScript([
        OP_SHA256, HASHLOCK, OP_EQUAL, OP_IF,
          pub_receiver, OP_CHECKSIG,
        OP_ELSE,
          REFUND, OP_CHECKLOCKTIMEVERIFY, OP_DROP,
          pub_sender, OP_CHECKSIG,
        OP_ENDIF,
    ])

# ─── CLI entrypoint ────────────────────────────────────────────────

if __name__ == "__main__":
    # ▼ Replace with your own testnet-compressed pubkeys (hex)
    sender_pubhex   = "02aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"
    receiver_pubhex = "03bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"

    sender_pub   = x(sender_pubhex)
    receiver_pub = x(receiver_pubhex)

    script = p2wsh_script(sender_pub, receiver_pub)
    
    # Create P2WSH address from script
    # P2WSH uses SHA256 of the script as the witness program
    import hashlib
    script_hash = hashlib.sha256(script).digest()
    
    # Create P2WSH address using the script hash
    from bitcoin.segwit_addr import encode
    addr = encode('tb', 0, script_hash)  # 'tb' for testnet, 'bc' for mainnet

    print("== HTLC P2WSH address (fund this on Bitcoin test-net) ==")
    print(addr)
    print()
    print("Preimage (hex):", PREIMAGE.hex())
    print("Hashlock (hex):", HASHLOCK.hex())
