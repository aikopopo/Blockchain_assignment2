import json  
import time  
from sha256 import sha256_hex_  
from signature import sign_synthetic, verify_synthetic  

def _address(_public):  
    return format(_public[0], "x") + ":" + format(_public[1], "x")  

def _public_key(_text):  
    _e, _n = _text.split(":")  
    return int(_e, 16), int(_n, 16)  

def _body(_tx):  
    _refs = [[i["txid"], i["index"]] for i in _tx["inputs"]]  
    _outs = [[o["address"], o["amount"], o["locked"]] for o in _tx["outputs"]]  
    return json.dumps([_tx["type"], _refs, _outs, _tx["note"], _tx["timestamp"]])  

def _output(_to, _amount, _locked=False):  
    return {"address": _to, "amount": _amount, "locked": _locked}  

def _make(_type, _inputs, _outputs, _note):  
    _tx = {"type": _type, "inputs": _inputs, "outputs": _outputs, "note": _note, "timestamp": int(time.time())}  
    _tx["id"] = sha256_hex_(_body(_tx))  
    return _tx  

def _key(_input):  
    return _input["txid"] + ":" + str(_input["index"])  

def _apply(_tx, _utxo):  
    for _in in _tx["inputs"]:  
        del _utxo[_key(_in)]  
    for _i, _out in enumerate(_tx["outputs"]):  
        _utxo[_tx["id"] + ":" + str(_i)] = _out  

def _locked_total(_utxo):  
    return sum(o["amount"] for o in _utxo.values() if o["locked"])  

def _check(_tx, _utxo, _used=()):  
    _type = _tx["type"]  
    if _type not in ("transfer", "stake", "unstake"):  
        return "this type is created only by the program"  
    if _tx["id"] != sha256_hex_(_body(_tx)):  
        return "wrong transaction id"  
    _refs = [_key(i) for i in _tx["inputs"]]  
    if not _refs or not _tx["outputs"]:  
        return "no inputs or no outputs"  
    if len(set(_refs)) != len(_refs):  
        return "the same output is used twice"  
    for _ref in _refs:  
        if _ref in _used:  
            return "output is already used by a waiting transaction"  
        if _ref not in _utxo:  
            return "input does not exist or is already spent"  
    _spent = [_utxo[r] for r in _refs]  
    _owner = _spent[0]["address"]  
    if any(o["address"] != _owner for o in _spent):  
        return "input does not belong to the sender"  
    for _in in _tx["inputs"]:  
        if not verify_synthetic(_body(_tx), _in["signature"], _public_key(_owner)):  
            return "wrong signature"  
    for _out in _tx["outputs"]:  
        if type(_out["amount"]) is not int or _out["amount"] <= 0:  
            return "amount must be a positive whole number"  
    if sum(o["amount"] for o in _spent) != sum(o["amount"] for o in _tx["outputs"]):  
        return "sum of inputs is not equal to sum of outputs"  
    if _type != "unstake" and any(o["locked"] for o in _spent):  
        return "a locked output cannot be spent"  
    if _type == "unstake" and not all(o["locked"] for o in _spent):  
        return "unstake must spend locked outputs"  
    _new_locked = [o for o in _tx["outputs"] if o["locked"]]  
    if _type == "stake" and (not _new_locked or any(o["address"] != _owner for o in _new_locked)):  
        return "stake must lock the sender's own coins"  
    if _type != "stake" and _new_locked:  
        return "only a stake may create locked outputs"  
    if _type == "unstake" and any(o["address"] != _owner for o in _tx["outputs"]):  
        return "unstake must return coins to the owner"  
    if _type == "unstake" and _locked_total(_utxo) - sum(o["amount"] for o in _spent) <= 0:  
        return "no locked coins would remain in the system"  
    return None  

def _build(_type, _sender, _private, _to, _amount, _utxo, _used, _note):  
    _want_locked = _type == "unstake"  
    if not _want_locked and (type(_amount) is not int or _amount <= 0):  
        return None, "amount must be a positive whole number"  
    _inputs, _total = [], 0  
    for _ref, _out in _utxo.items():  
        if _ref in _used or _out["address"] != _sender or _out["locked"] != _want_locked:  
            continue  
        if not _want_locked and _total >= _amount:  
            break  
        _txid, _index = _ref.split(":")  
        _inputs.append({"txid": _txid, "index": int(_index)})  
        _total += _out["amount"]  
    if _want_locked:  
        _amount = _total  
    if _total == 0 or _total < _amount:  
        return None, "not enough coins: have " + str(_total) + ", need " + str(_amount)  
    _outputs = [_output(_to, _amount, _type == "stake")]  
    if _total > _amount:  
        _outputs.append(_output(_sender, _total - _amount))  
    _tx = _make(_type, _inputs, _outputs, _note)  
    _sig = sign_synthetic(_body(_tx), _private)  
    for _in in _tx["inputs"]:  
        _in["signature"] = _sig  
    return _tx, None  
