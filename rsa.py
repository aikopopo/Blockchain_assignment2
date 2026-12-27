import random  
rng_lm = random.SystemRandom()  

def power_mod_lm(base_lm, exp_lm, mod_lm):  
    result_lm = 1  
    base_lm %= mod_lm  
    while exp_lm > 0:  
        if exp_lm & 1:  
            result_lm = (result_lm * base_lm) % mod_lm  
        base_lm = (base_lm * base_lm) % mod_lm  
        exp_lm >>= 1  
    return result_lm  

def inverse_lm(a_lm, m_lm):  
    old_r_lm, r_lm = a_lm, m_lm  
    old_s_lm, s_lm = 1, 0  
    while r_lm != 0:  
        q_lm = old_r_lm // r_lm  
        old_r_lm, r_lm = r_lm, old_r_lm - q_lm * r_lm  
        old_s_lm, s_lm = s_lm, old_s_lm - q_lm * s_lm  
    if old_r_lm != 1:  
        return None  
    return old_s_lm % m_lm  

def is_prime_lm(n_lm, rounds_lm=40):  
    if n_lm < 2:  
        return False  
    for p_lm in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):  
        if n_lm % p_lm == 0:  
            return n_lm == p_lm  
    d_lm, s_lm = n_lm - 1, 0  
    while d_lm % 2 == 0:  
        d_lm //= 2  
        s_lm += 1  
    for _ in range(rounds_lm):  
        x_lm = power_mod_lm(rng_lm.randrange(2, n_lm - 1), d_lm, n_lm)  
        if x_lm == 1 or x_lm == n_lm - 1:  
            continue  
        for _ in range(s_lm - 1):  
            x_lm = (x_lm * x_lm) % n_lm  
            if x_lm == n_lm - 1:  
                break  
        else:  
            return False  
    return True  

def random_prime_lm(bits_lm):  
    while True:  
        c_lm = rng_lm.getrandbits(bits_lm) | (3 << (bits_lm - 2)) | 1  
        if is_prime_lm(c_lm):  
            return c_lm  

def generate_keys_lm(bits_lm=512):  
    e_lm = 65537  
    while True:  
        p_lm = random_prime_lm(bits_lm // 2)  
        q_lm = random_prime_lm(bits_lm // 2)  
        d_lm = inverse_lm(e_lm, (p_lm - 1) * (q_lm - 1))  
        if p_lm != q_lm and d_lm is not None:  
            n_lm = p_lm * q_lm  
            return (e_lm, n_lm), (d_lm, n_lm)  

def encrypt_lm(message_lm, public_lm):  
    e_lm, n_lm = public_lm  
    size_lm = (n_lm.bit_length() - 1) // 8 - 1  
    data_lm = message_lm.encode("utf-8")  
    parts_lm = []  
    for i_lm in range(0, len(data_lm), size_lm):  
        block_lm = b"\x01" + data_lm[i_lm:i_lm + size_lm]  
        parts_lm.append(power_mod_lm(int.from_bytes(block_lm, "big"), e_lm, n_lm))  
    return parts_lm  

def decrypt_lm(cipher_lm, private_lm):  
    d_lm, n_lm = private_lm  
    data_lm = b""  
    for c_lm in cipher_lm:  
        m_lm = power_mod_lm(c_lm, d_lm, n_lm)  
        data_lm += m_lm.to_bytes((m_lm.bit_length() + 7) // 8, "big")[1:]  
    return data_lm.decode("utf-8", errors="replace")  
