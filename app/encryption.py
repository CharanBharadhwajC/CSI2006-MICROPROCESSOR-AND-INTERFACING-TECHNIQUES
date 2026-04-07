def xor_encrypt(data, key=15):
    return bytes([byte ^ key for byte in data])

def xor_decrypt(data, key=15):
    return bytes([byte ^ key for byte in data])
