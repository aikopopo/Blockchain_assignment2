from sha256 import sha256_hex_  
from rsa import power_mod_lm  

def sign_synthetic(message_synthetic, private_synthetic):  
    d_synthetic, n_synthetic = private_synthetic  
    h_synthetic = int(sha256_hex_(message_synthetic), 16)  
    return power_mod_lm(h_synthetic, d_synthetic, n_synthetic)  

def verify_synthetic(message_synthetic, signature_synthetic, public_synthetic):  
    e_synthetic, n_synthetic = public_synthetic  
    if type(signature_synthetic) is not int or not 0 <= signature_synthetic < n_synthetic:  
        return False  
    h_synthetic = int(sha256_hex_(message_synthetic), 16)  
    return power_mod_lm(signature_synthetic, e_synthetic, n_synthetic) == h_synthetic  
