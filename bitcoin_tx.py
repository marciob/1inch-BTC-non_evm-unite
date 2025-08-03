# non_evm/htlc_demo.py
from hashlib import sha256
from bitcoin_tx import (
    Script,
    script_address,
    OP_SHA256,
    OP_EQUAL,
    OP_IF,
    OP_CHECKSIG,
    OP_ELSE,
    OP_CHECKLOCKTIMEVERIFY,
    OP_DROP,
    OP_ENDIF,
)

# --- parameters: replace these with your own test-net pubkeys from Electrum/Esparrow ---
PUB_SENDER    = bytes.fromhex("02aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa")
PUB_RECEIVER  = bytes.fromhex("03bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb")

# use the same preimage & refund window as your Vault.refundTime (e.g. 12 h)
PREIMAGE = b"0xdeadbeef"
HASHLOCK = sha256(PREIMAGE).digest()
REFUND    = 60 * 60 * 12  # 12 hours

def p2wsh_script(pub_sender: bytes, pub_receiver: bytes) -> Script:
    return Script([
        OP_SHA256, HASHLOCK, OP_EQUAL, OP_IF,
            pub_receiver, OP_CHECKSIG,
        OP_ELSE,
            REFUND, OP_CHECKLOCKTIMEVERIFY, OP_DROP,
            pub_sender, OP_CHECKSIG,
        OP_ENDIF,
    ])

if __name__ == "__main__":
    script = p2wsh_script(PUB_SENDER, PUB_RECEIVER)
    addr   = script_address(script, testnet=True)  # generates tb1q… on test-net
    print("== HTLC P2WSH address (fund this on Bitcoin test-net) ==")
    print(addr)
    print()
    print("Preimage (to redeem):", PREIMAGE.hex())
