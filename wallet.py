import os  
from chain import load_suggested, save_  
from rsa import generate_keys_lm  
from transaction import _address, _make, _output, _build, _check, _apply  
from pos import utxo_bot, used_outputs_bot, new_chain_bot  

def load_wallet_(path_):  
    return load_suggested(path_) if os.path.exists(path_) else {}  

def new_key_(wallet_, name_):  
    accounts_ = load_wallet_(wallet_)  
    if not name_ or name_ in accounts_:  
        raise ValueError("name is empty or already used")  
    public_, private_ = generate_keys_lm()  
    address_ = _address(public_)  
    accounts_[name_] = {"address_": address_, "private_": list(private_)}  
    save_(wallet_, accounts_)  
    return address_  

def start_chain_(chain_, wallet_, name_="Victor_bot"):  
    new_chain_bot(chain_, new_key_(wallet_, name_))  

def create_account_(chain_, wallet_, name_):  #artificial
    address_ = new_key_(wallet_, name_)  #artificial 
    data_ = load_suggested(chain_)  #artificial 
    data_["pending"].append(_make("faucet", [], [_output(address_, 100)], "welcome"))  #artificial 
    save_(chain_, data_)  #artificial 
    return address_  #artificial 

def keys_(wallet_):  #artificial 
    return {a["address_"]: tuple(a["private_"]) for a in load_wallet_(wallet_).values()}  #artificial 

def balance_(set_, address_):  #artificial 
    mine_ = [o for o in set_.values() if o["address"] == address_]  #artificial 
    free_ = sum(o["amount"] for o in mine_ if not o["locked"])  #artificial 
    return free_, sum(o["amount"] for o in mine_) - free_  #artificial 

def send_(chain_, wallet_, type_, sender_, to_, amount_, note_="machine-made"):  #artificial 
    accounts_ = load_wallet_(wallet_)  #artificial 
    if sender_ not in accounts_ or to_ not in accounts_:  #artificial 
        return None, "unknown account"  #artificial 
    data_ = load_suggested(chain_)  #artificial 
    set_ = utxo_bot(data_["blocks"])  #artificial 
    used_ = used_outputs_bot(data_["pending"])  #artificial 
    account_ = accounts_[sender_]  #artificial 
    tx_, error_ = _build(type_, account_["address_"], tuple(account_["private_"]), accounts_[to_]["address_"], amount_, set_, used_, note_)  #artificial 
    if error_:  #artificial 
        return None, error_  #artificial 
    for waiting_ in data_["pending"]:  #artificial 
        if waiting_["type"] != "faucet" and not _check(waiting_, set_):  #artificial 
            _apply(waiting_, set_)  #artificial 
    error_ = _check(tx_, set_, used_)  #artificial 
    if error_:  #artificial 
        return None, error_  #artificial 
    data_["pending"].append(tx_)  #artificial 
    save_(chain_, data_)  #artificial 
    return tx_, None  #artificial 
