from sha256 import sha256_hex_  
from merkle import merkle_root_  
from chain import load_suggested, ZERO_HASH_  
from signature import verify_synthetic  
from transaction import _apply, _check, _body, _public_key  
from pos import record_bot, header_text_bot, stakes_bot, choose_validator_bot  

def check_header_llm(blocks_llm, i_llm):  
    b_llm = blocks_llm[i_llm]  
    llm = b_llm["header"]  
    if llm["number"] != i_llm:  
        return "wrong block number"  
    if llm["prev_hash"] != (ZERO_HASH_ if i_llm == 0 else blocks_llm[i_llm - 1]["hash"]):  
        return "wrong previous hash"  
    if llm["merkle_root"] != merkle_root_([record_bot(t) for t in b_llm["transactions"]]):  
        return "wrong Merkle root"  
    if b_llm["hash"] != sha256_hex_(header_text_bot(llm)):  
        return "wrong block hash"  
    return None  

def check_validator_llm(block_llm, i_llm, set_llm):  
    llm = block_llm["header"]  
    if i_llm == 0:  
        return None  
    totals_llm = stakes_bot(set_llm)  
    if not totals_llm or llm["validator"] != choose_validator_bot(llm["prev_hash"], i_llm, totals_llm):  
        return "wrong validator"  
    if not verify_synthetic(block_llm["hash"], llm["signature"], _public_key(llm["validator"])):  
        return "wrong validator signature"  
    return None  

def check_transactions_llm(block_llm, i_llm, set_llm, seen_llm, accounts_llm):  
    txs_llm = block_llm["transactions"]  
    if i_llm == 0 and (len(txs_llm) != 1 or txs_llm[0]["type"] != "genesis"):  
        return "bad genesis block"  
    if i_llm > 0 and sum(t["type"] == "reward" for t in txs_llm) != 1:  
        return "there must be exactly one reward"  
    for t_llm in txs_llm:  
        if t_llm["id"] in seen_llm or t_llm["id"] != sha256_hex_(_body(t_llm)):  
            return "wrong or repeated transaction id"  
        seen_llm.add(t_llm["id"])  
        outs_llm = t_llm["outputs"]  
        kind_llm = t_llm["type"]  
        if kind_llm in ("genesis", "faucet", "reward"):  
            value_llm = {"genesis": 50, "faucet": 100, "reward": 10}[kind_llm]  
            if t_llm["inputs"] or len(outs_llm) != 1 or outs_llm[0]["amount"] != value_llm or outs_llm[0]["locked"] != (kind_llm == "genesis"):  
                return "bad " + kind_llm + " transaction"  
            if kind_llm == "genesis" and i_llm != 0:  
                return "genesis outside the first block"  
            if kind_llm == "reward" and outs_llm[0]["address"] != block_llm["header"]["validator"]:  
                return "reward does not go to the validator"  
            if kind_llm != "reward":  
                if outs_llm[0]["address"] in accounts_llm:  
                    return "second faucet or faucet for the starting validator"  
                accounts_llm.add(outs_llm[0]["address"])  
        else:  
            error_llm = _check(t_llm, set_llm)  
            if error_llm:  
                return error_llm  
        _apply(t_llm, set_llm)  
    return None  

def check_total_llm(i_llm, set_llm, accounts_llm):  
    expected_llm = 50 + 100 * (len(accounts_llm) - 1) + 10 * i_llm  
    if sum(o["amount"] for o in set_llm.values()) != expected_llm:  
        return "wrong total number of coins"  
    return None  

def verify_chain_llm(patllm):  
    blocks_llm = load_suggested(patllm)["blocks"]  
    set_llm, seen_llm, accounts_llm = {}, set(), set()  
    for i_llm in range(len(blocks_llm)):  
        try:  
            error_llm = check_header_llm(blocks_llm, i_llm)  
            error_llm = error_llm or check_validator_llm(blocks_llm[i_llm], i_llm, set_llm)  
            error_llm = error_llm or check_transactions_llm(blocks_llm[i_llm], i_llm, set_llm, seen_llm, accounts_llm)  
            error_llm = error_llm or check_total_llm(i_llm, set_llm, accounts_llm)  
        except (KeyError, TypeError, ValueError, IndexError):  
            error_llm = "damaged data"  
        if error_llm:  
            return "Block " + str(i_llm) + ": " + error_llm + " (llm)"  
    return "Blockchain is valid"  
