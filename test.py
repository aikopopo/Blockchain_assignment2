import os  
import tempfile  
import unittest  
from rsa import power_mod_lm, generate_keys_lm, encrypt_lm, decrypt_lm  
from signature import sign_synthetic, verify_synthetic  
from chain import load_suggested  
from transaction import _build, _check, _body  
from pos import create_block_bot, utxo_bot, choose_validator_bot  
from wallet import start_chain_, create_account_, keys_, send_, load_wallet_  
from verification import verify_chain_llm  

class TestCrypto_erated(unittest.TestCase):  
    def test_small_rsa_(self):  
        self.assertEqual(power_mod_lm(65, 17, 3233), 2790)  
        self.assertEqual(power_mod_lm(2790, 2753, 3233), 65)  
    def test_encrypt_(self):  
        public_, private_ = generate_keys_lm()  # [AI]
        wrong_ = generate_keys_lm()[1]  # [AI]
        text_ = "hello " * 40  # [AI]
        cipher_ = encrypt_lm(text_, public_)  # [AI]
        self.assertEqual(decrypt_lm(cipher_, private_), text_)  # [AI]
        self.assertNotEqual(decrypt_lm(cipher_, wrong_), text_)  # [AI]
    def test_signature_(self):  # [AI]
        public_, private_ = generate_keys_lm()  # [AI]
        signed_ = sign_synthetic("m", private_)  # [AI]
        self.assertTrue(verify_synthetic("m", signed_, public_))  # [AI]
        self.assertFalse(verify_synthetic("x", signed_, public_))  # [AI]
        self.assertFalse(verify_synthetic("m", signed_, generate_keys_lm()[0]))  # [AI]

class TestRules_erated(unittest.TestCase):  # [AI]
    def setUp(self):  # [AI]
        folder_ = tempfile.mkdtemp()  # [AI]
        self.chain_ = os.path.join(folder_, "c.json")  # [AI]
        self.wallet_ = os.path.join(folder_, "w.json")  # [AI]
        start_chain_(self.chain_, self.wallet_)  # [AI]
        create_account_(self.chain_, self.wallet_, "Alice_")  # [AI]
        create_block_bot(self.chain_, keys_(self.wallet_))  # [AI]
    def send_it_(self, kind_, who_, amount_):  # [AI]
        return send_(self.chain_, self.wallet_, kind_, who_, "Victor_bot", amount_)  # [AI]
    def test_rejections_(self):  # [AI]
        for amount_ in (0, -5, 1.5, 500):  # [AI]
            self.assertIsNotNone(self.send_it_("transfer", "Alice_", amount_)[1])  # [AI]
        self.assertIsNone(self.send_it_("transfer", "Alice_", 10)[1])  # [AI]
        self.assertIsNotNone(self.send_it_("transfer", "Alice_", 10)[1])  # [AI]
    def test_last_stake_(self):  # [AI]
        self.assertEqual(self.send_it_("unstake", "Victor_bot", 0)[1], "no locked coins would remain in the system")  # [AI]
    def test_locked_and_signature_(self):  # [AI]
        set_ = utxo_bot(load_suggested(self.chain_)["blocks"])  # [AI]
        victor_ = load_wallet_(self.wallet_)["Victor_bot"]  # [AI]
        address_ = victor_["address_"]  # [AI]
        key_ = tuple(victor_["private_"])  # [AI]
        tx_ = _build("unstake", address_, key_, address_, 0, set_, set(), "machine-made")[0]  # [AI]
        tx_["type"] = "transfer"  # [AI]
        self.assertEqual(_check(tx_, set_), "wrong transaction id")  # [AI]
        from sha256 import sha256_hex_  # [AI]
        tx_["id"] = sha256_hex_(_body(tx_))  # [AI]
        self.assertEqual(_check(tx_, set_), "wrong signature")  # [AI]
        tx_["inputs"][0]["signature"] = sign_synthetic(_body(tx_), key_)  # [AI]
        self.assertEqual(_check(tx_, set_), "a locked output cannot be spent")  # [AI]
    def test_pos_(self):  # [AI]
        self.assertEqual(choose_validator_bot("0" * 64, 1, {"a": 5}), "a")  # [AI]
        self.assertEqual(verify_chain_llm(self.chain_), "Blockchain is valid")  # [AI]

if __name__ == "__main__":  
    unittest.main()  
