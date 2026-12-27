# Blockchain Technologies 1: Assignment 2 

**Warning:** learning project only. The keys are small and the code is not audited. Never use it for real data or money.

## Run
    python3 client.py chain_pos.json wallet.json   # second terminal: same command
    python3 demo.py                                # scenario, 4 attacks, 100-block experiment
    python3 test.py

## Algorithm
RSA, 512-bit modulus, Miller-Rabin, own modular exponentiation and extended Euclid.
The signature is the private-key operation on SHA-256 (own, from Assignment 1).

## Known limits
- Textbook RSA without padding; private keys are stored unencrypted.
- No file locking: two clients must not write at the same moment.
- The Merkle tree from Assignment 1 duplicates the last leaf; duplicate transaction ids are rejected by verification.
- An attacker holding the validators' keys can rewrite the chain.
- An account whose faucet was never put in a block cannot be detected from the chain file alone.

