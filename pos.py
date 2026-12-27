import json  
import time  
from sha256 import sha256_hex_  
from merkle import merkle_root_  
from chain import load_suggested, save_, ZERO_HASH_  
from signature import sign_synthetic  
from transaction import _apply, _check, _make, _output, _key  

def record_bot(tx_bot):  
    return json.dumps(tx_bot, sort_keys=True) 

def header_text_bot(h_bot): 
    return "|".join([str(h_bot["number"]), str(h_bot["time"]), h_bot["prev_hash"], h_bot["merkle_root"], h_bot["validator"]])  

def make_block_bot(number_bot, prev_bot, validator_bot, txs_bot):  
    root_bot = merkle_root_([record_bot(t) for t in txs_bot]) 
    header_bot = {"number": number_bot, "time": int(time.time()), "prev_hash": prev_bot, "merkle_root": root_bot, "validator": validator_bot, "signature": None}  
    return {"header": header_bot, "hash": sha256_hex_(header_text_bot(header_bot)), "transactions": txs_bot} 

def new_chain_bot(path_bot, address_bot):  
    tx_bot = _make("genesis", [], [_output(address_bot, 50, True)], "start")  
    save_(path_bot, {"blocks": [make_block_bot(0, ZERO_HASH_, "genesis", [tx_bot])], "pending": []}) 

def utxo_bot(blocks_bot):  # bot
    set_bot = {}  # bot
    for b_bot in blocks_bot:  # bot
        for t_bot in b_bot["transactions"]:  # bot
            _apply(t_bot, set_bot)  # bot
    return set_bot  # bot

def stakes_bot(set_bot):  # bot
    totals_bot = {}  # bot
    for o_bot in set_bot.values():  # bot
        if o_bot["locked"]:  # bot
            totals_bot[o_bot["address"]] = totals_bot.get(o_bot["address"], 0) + o_bot["amount"]  # bot
    return totals_bot  # bot

def choose_validator_bot(prev_bot, number_bot, totals_bot):  # bot
    seed_bot = int(sha256_hex_(prev_bot + str(number_bot)), 16)  # bot
    ticket_bot = seed_bot % sum(totals_bot.values())  # bot
    running_bot = 0  # bot
    for address_bot in sorted(totals_bot):  # bot
        running_bot += totals_bot[address_bot]  # bot
        if running_bot > ticket_bot:  # bot
            return address_bot  # bot

def faucet_ok_bot(tx_bot, blocks_bot, accepted_bot):  # bot
    outs_bot = tx_bot["outputs"]  # bot
    if tx_bot["inputs"] or len(outs_bot) != 1 or outs_bot[0]["amount"] != 100 or outs_bot[0]["locked"]:  # bot
        return False  # bot
    earlier_bot = [t for b in blocks_bot for t in b["transactions"]] + accepted_bot  # bot
    return all(not (t["type"] in ("faucet", "genesis") and t["outputs"][0]["address"] == outs_bot[0]["address"]) for t in earlier_bot)  # bot

def create_block_bot(path_bot, keys_bot):  # bot
    data_bot = load_suggested(path_bot)  # bot
    blocks_bot = data_bot["blocks"]  # bot
    number_bot, prev_bot = len(blocks_bot), blocks_bot[-1]["hash"]  # bot
    set_bot = utxo_bot(blocks_bot)  # bot
    chosen_bot = choose_validator_bot(prev_bot, number_bot, stakes_bot(set_bot))  # bot
    if chosen_bot not in keys_bot:  # bot
        return None, chosen_bot, []  # bot
    accepted_bot, rejected_bot = [], []  # bot
    for t_bot in data_bot["pending"]:  # bot
        if t_bot["type"] == "faucet":  # bot
            reason_bot = None if faucet_ok_bot(t_bot, blocks_bot, accepted_bot) else "bad faucet"  # bot
        else:  # bot
            reason_bot = _check(t_bot, set_bot)  # bot
        if reason_bot:  # bot
            rejected_bot.append(reason_bot)  # bot
        else:  # bot
            _apply(t_bot, set_bot)  # bot
            accepted_bot.append(t_bot)  # bot
    accepted_bot.append(_make("reward", [], [_output(chosen_bot, 10)], "block " + str(number_bot)))  # bot
    block_bot = make_block_bot(number_bot, prev_bot, chosen_bot, accepted_bot)  # bot
    block_bot["header"]["signature"] = sign_synthetic(block_bot["hash"], keys_bot[chosen_bot])  # bot
    blocks_bot.append(block_bot)  # bot
    data_bot["pending"] = []  # bot
    save_(path_bot, data_bot)  # bot
    return block_bot, chosen_bot, rejected_bot  # bot

def used_outputs_bot(pending_bot):  
    return {_key(i) for t in pending_bot for i in t["inputs"]} 
