import json
import secrets

from Crypto.Cipher import AES
from Crypto.Hash import SHA256
from Crypto.Util.Padding import pad, unpad


def hash_key(key):
    key = str.encode(key)
    sha = SHA256.new()
    sha.update(key)
    hashed_key = sha.digest().hex().upper()
    return hashed_key[:16].encode()


def encrypt_string_cbc(str_to_encrypt, raw_key):
    try:
        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_CBC)  # 创建 CBC 模式的加密器
        iv = cipher.iv  # 获取生成的 IV
        ct_bytes = cipher.encrypt(pad(str_to_encrypt, AES.block_size))
        return iv + ct_bytes
    except Exception as e:
        print("Encryption error: ", e)


def decrypt_string_cbc(enc_data, raw_key):
    try:
        # 提取 IV 和密文
        iv = enc_data[:16]  # IV 的长度是 16 字节
        ct = enc_data[16:]  # 剩余部分是密文

        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_CBC, iv=iv)  # 使用 IV 创建解密器
        decrypted_data = unpad(cipher.decrypt(ct), AES.block_size)  # 解密并去填充

        return decrypted_data.decode("utf-8")  # 返回解密后的数据
    except Exception as e:
        print("Decryption error: ", e)
        return None


def encrypt_string_gcm(str_to_encrypt, raw_key):
    try:
        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_GCM)  # 创建 GCM 模式的加密器
        ct_bytes, tag = cipher.encrypt_and_digest(str_to_encrypt)

        # 返回密文、标签和随机 IV，共同构成加密结果
        return cipher.nonce + tag + ct_bytes
    except Exception as e:
        print("Encryption error: ", e)
        return None


def decrypt_string_gcm(enc_data, raw_key):
    try:
        # 提取 nonce、标签和密文
        nonce = enc_data[:16]  # GCM nonce（IV）的长度一般是16字节
        tag = enc_data[16:32]  # 标签的长度一般是16字节
        ct = enc_data[32:]  # 其余部分是密文

        key = hash_key(raw_key)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)  # 使用 nonce 创建解密器
        decrypted_data = cipher.decrypt_and_verify(ct, tag)  # 解密并验证标签

        return decrypted_data.decode("utf-8")  # 返回解密后的数据
    except Exception as e:
        print("Decryption error: ", e)
        return None


def read_model_key(key_file):
    try:
        with open(key_file, "r") as f:
            data = json.load(f)
            model_key = data["model_key"]
            return model_key
    except FileNotFoundError as e:
        print("FileNotFoundError: ", e)
    except KeyError as e:
        print("KeyError: ", e)


model_file = r"D:\defect_detection\models\启东\20250909\qd-qipao-20250909.onnx"
encrypted_model_file = r"D:\defect_detection\models\启东\20250909\lvguan-src-gpu.onnx"


def main():
    # raw_key = secrets.token_bytes(32)
    raw_key = bytes.fromhex("8207c7d828461b00a23010600c872fae382c04492b3f057d2b801a0830d15319")

    # 读取模型文件
    with open(model_file, "rb") as f:
        file_content = f.read()
    # 对文件内容进行加密
    encrypted_content = encrypt_string_gcm(file_content, raw_key.hex())
    # 将加密后的内容写入新文件
    with open(encrypted_model_file, "wb") as f:
        f.write(encrypted_content)

    print("请将Raw key复制到指定文件src/util.py位置：", raw_key.hex())


# 运行 main 函数
if __name__ == "__main__":
    main()
