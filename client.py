import os  
import sys  
import time  
from chain import load_suggested  
from merkle import merkle_proof_, verify_proof_synthetic 
from pos import utxo_bot, create_block_bot, record_bot  
from wallet import load_wallet_, start_chain_, create_account_, keys_, balance_, send_  
from verification import verify_chain_llm  

def _names(_wallet):  
    return {a["address_"]: n for n, a in load_wallet_(_wallet).items()}  

def _short(_address, _book):  
    _key = _address.split(":")[-1]  
    return _book.get(_address, "unknown") + " (" + _key[:4] + "..." + _key[-4:] + ")" 

def _print_tx(_tx, _book):  
    print("  tx " + _tx["id"])  
    print("     type: " + _tx["type"] + "   note: " + _tx["note"])  
    for _in in _tx["inputs"]:  
        print("     in:  " + _in["txid"] + " #" + str(_in["index"]))  
    for _out in _tx["outputs"]: 
        print("     out: " + str(_out["amount"]) + " -> " + _short(_out["address"], _book) + (" [locked]" if _out["locked"] else ""))  

def _accounts(_chain, _wallet):  
    _set = utxo_bot(load_suggested(_chain)["blocks"]) 
    for _address, _name in _names(_wallet).items(): 
        _free, _locked = balance_(_set, _address) 
        print(_short(_address, {_address: _name}) + "  Available: " + str(_free) + "  Locked: " + str(_locked)) 

def _block(_chain, _wallet): 
    _blocks = load_suggested(_chain)["blocks"]  # assistant
    print("Blocks: 0.." + str(len(_blocks) - 1))  # assistant
    _text = input("Block number: ").strip()  # assistant
    if not _text.isdigit() or int(_text) >= len(_blocks):  # assistant
        print("No such block")  # assistant
        return  # assistant
    _b = _blocks[int(_text)]  # assistant
    _h = _b["header"]  # assistant
    _book = _names(_wallet)  # assistant
    print("Number: " + str(_h["number"]) + "\nTime: " + time.ctime(_h["time"]))  # assistant
    print("Hash: " + _b["hash"] + "\nPrevious: " + _h["prev_hash"] + "\nMerkle root: " + _h["merkle_root"])  # assistant
    print("validator: " + ("-" if _h["number"] == 0 else _short(_h["validator"], _book)))  # assistant
    for _tx in _b["transactions"]:  # assistant
        _print_tx(_tx, _book)  # assistant

def _find(_chain, _wallet): 
    _data = load_suggested(_chain)  # assistant
    _id = input("Transaction id: ").strip()  # assistant
    _places = [(t, "confirmed, block " + str(i)) for i, b in enumerate(_data["blocks"]) for t in b["transactions"]]  # assistant
    _places += [(t, "waiting") for t in _data["pending"]]  # assistant
    for _tx, _status in _places:  # assistant
        if _tx["id"] == _id:  # assistant
            print("Status: " + _status)  # assistant
            _print_tx(_tx, _names(_wallet))  # assistant
            return  # assistant
    print("Not found")  # assistant

def _history(_chain, _wallet): 
    _book = _names(_wallet)  # assistant
    _wanted = input("Account name: ").strip()  # assistant
    _mine = [a for a, n in _book.items() if n == _wanted]  # assistant
    if not _mine:  # assistant
        print("Unknown account")  # assistant
        return  # assistant
    _me = _mine[0]  # assistant
    _blocks = load_suggested(_chain)["blocks"]  # assistant
    _free, _locked = balance_(utxo_bot(_blocks), _me)  # assistant
    print("Account: " + _short(_me, _book) + "  Available: " + str(_free) + "  Locked: " + str(_locked))  # assistant
    print("Block  Type      From / To                  Amount")  # assistant
    _seen = {}  # assistant
    for _i, _b in enumerate(_blocks):  # assistant
        for _tx in _b["transactions"]:  # assistant
            _spent = [_seen[(x["txid"], x["index"])] for x in _tx["inputs"]]  # assistant
            for _n, _out in enumerate(_tx["outputs"]):  # assistant
                _seen[(_tx["id"], _n)] = _out  # assistant
            _paid = sum(o["amount"] for o in _spent if o["address"] == _me)  # assistant
            _got = sum(o["amount"] for o in _tx["outputs"] if o["address"] == _me)  # assistant
            if not _paid and not _got:  # assistant
                continue  # assistant
            _other = "-"  # assistant
            _delta = _got - _paid  # assistant
            if _tx["type"] == "transfer" and _paid:  # assistant
                _other = "to " + ", ".join(_book.get(o["address"], "unknown") for o in _tx["outputs"] if o["address"] != _me)  # assistant
            elif _tx["type"] == "transfer":  # assistant
                _other = "from " + _book.get(_spent[0]["address"], "unknown")  # assistant
            elif _tx["type"] in ("stake", "unstake"):  # assistant
                _delta = sum(o["amount"] for o in _tx["outputs"] if o["locked"]) if _tx["type"] == "stake" else _got  # assistant
                _other = "lock" if _tx["type"] == "stake" else "unlock"  # assistant
            print(str(_i).ljust(7) + _tx["type"].ljust(10) + _other.ljust(27) + format(_delta, "+d"))  # assistant

def _send(_chain, _wallet, _type):  # assistant
    _from = input("Account name: ").strip()  # assistant
    _to = input("Receiver name: ").strip() if _type == "transfer" else _from  # assistant
    _amount = 0  # assistant
    _note = ""  # assistant
    if _type != "unstake":  # assistant
        _text = input("Amount: ").strip()  # assistant
        _amount = int(_text) if _text.isdigit() else 0  # assistant
    if _type == "transfer":  # assistant
        _note = input("Note: ").strip()  # assistant
    _tx, _error = send_(_chain, _wallet, _type, _from, _to, _amount, _note)  # assistant
    print("Rejected: " + _error if _error else "Waiting: " + _tx["id"])  # assistant

def _create_block(_chain, _wallet):  # assistant
    _b, _who, _bad = create_block_bot(_chain, keys_(_wallet))  # assistant
    _label = _short(_who, _names(_wallet))  # assistant
    if _b is None:  # assistant
        print("It is the turn of " + _label + ", this wallet has no key")  # assistant
        return  # assistant
    for _reason in _bad:  # assistant
        print("Dropped: " + _reason)  # assistant
    print("Block " + str(_b["header"]["number"]) + " created by " + _label + "\nHash: " + _b["hash"])  # assistant

def _waiting(_chain, _wallet):  
    _pending = load_suggested(_chain)["pending"]  
    print("Waiting transactions: " + str(len(_pending))) 
    for _tx in _pending:  
        _print_tx(_tx, _names(_wallet))  

def _proof(_chain):  # assistant
    _blocks = load_suggested(_chain)["blocks"]  # assistant
    _bn = input("Block number: ").strip()  # assistant
    _tn = input("Transaction index: ").strip()  # assistant
    if not (_bn.isdigit() and _tn.isdigit() and int(_bn) < len(_blocks) and int(_tn) < len(_blocks[int(_bn)]["transactions"])):  # assistant
        print("No such block or transaction")  # assistant
        return  # assistant
    _records = [record_bot(t) for t in _blocks[int(_bn)]["transactions"]]  # assistant
    _path = merkle_proof_(_records, int(_tn))  # assistant
    for _sibling, _side in _path:  # assistant
        print("  " + _side + ": " + _sibling)  # assistant
    _ok = verify_proof_synthetic(_records[int(_tn)], _path, _blocks[int(_bn)]["header"]["merkle_root"])  # assistant
    print("Transaction belongs to the block" if _ok else "Proof FAILED")  # assistant

def _main():  
    _chain = sys.argv[1] if len(sys.argv) > 1 else "chain_pos.json"  # assistant
    _wallet = sys.argv[2] if len(sys.argv) > 2 else "wallet.json"  # assistant
    if not os.path.exists(_chain):  # assistant
        start_chain_(_chain, _wallet)  # assistant
    while True:  # assistant
        print("\n1 Create account  2 Accounts  3 Send  4 Stake  5 Unstake  6 Create block")  # assistant
        print("7 Waiting  8 Block  9 Find tx  10 History  11 Verify  12 Merkle proof  0 Exit")  # assistant
        print("View: virtual assistant")  # assistant
        _choice = input("> ").strip()  # assistant
        if _choice == "0":  # assistant
            break  # assistant
        if _choice == "1":  # assistant
            try:  # assistant
                create_account_(_chain, _wallet, input("New name: ").strip())  # assistant
                print("Account created, faucet is waiting")  # assistant
            except ValueError as _problem:  # assistant
                print(_problem)  # assistant
        elif _choice == "2":  # assistant
            _accounts(_chain, _wallet)  # assistant
        elif _choice in ("3", "4", "5"):  # assistant
            _send(_chain, _wallet, {"3": "transfer", "4": "stake", "5": "unstake"}[_choice])  # assistant
        elif _choice == "6":  # assistant
            _create_block(_chain, _wallet)  # assistant
        elif _choice == "7":  # assistant
            _waiting(_chain, _wallet)  # assistant
        elif _choice == "8":  # assistant
            _block(_chain, _wallet)  # assistant
        elif _choice == "9":  # assistant
            _find(_chain, _wallet)  # assistant
        elif _choice == "10":  # assistant
            _history(_chain, _wallet)  # assistant
        elif _choice == "11":  # assistant
            print(verify_chain_llm(_chain))  # assistant
        elif _choice == "12":  # assistant
            _proof(_chain)  # assistant
        else:  # assistant
            print("Unknown command")  # assistant
        print("View: virtual assistant")  # assistant

if __name__ == "__main__":  
    _main()  
