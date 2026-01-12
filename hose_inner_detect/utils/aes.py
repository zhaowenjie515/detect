# encoding: utf-8
from Crypto.Cipher import AES
from binascii import a2b_hex
import hashlib


class PrpCrypt:
    """
    AES加密解密工具类
    支持 AES-128 (16字节密钥)、AES-192 (24字节密钥) 和 AES-256 (32字节密钥)
    """

    def __init__(self, key: str):
        """
        初始化加密器
        :param key: 加密密钥，将自动处理为合适的长度
        """
        self.key = self._process_key(key)
        self.mode = AES.MODE_CBC
        self.iv = b"0000000000000000"  # 初始化向量

    def _process_key(self, key: str) -> bytes:
        """
        处理密钥，确保长度符合AES要求
        """
        key_bytes = key.encode("utf-8")
        key_length = len(key_bytes)

        # 根据密钥长度选择适当的处理方式
        if key_length == 16 or key_length == 24 or key_length == 32:
            return key_bytes

        # 对于不符合长度的密钥，使用SHA256哈希并截取
        hashed = hashlib.sha256(key_bytes).digest()

        # 根据需求返回16/24/32字节的密钥
        return hashed[:16]  # 默认使用AES-128

    def decrypt(self, encrypted_text: str) -> str:
        """
        解密文本
        :param encrypted_text: 十六进制字符串格式的加密文本
        :return: 解密后的原始文本
        """
        try:
            cryptor = AES.new(self.key, self.mode, self.iv)
            encrypted_bytes = a2b_hex(encrypted_text)

            plain_text = cryptor.decrypt(encrypted_bytes)

            return bytes.decode(plain_text).rstrip("\0")
        except Exception as e:
            raise ValueError(f"解密失败: {str(e)}")


if __name__ == "__main__":
    pc = PrpCrypt("keykeykeykeyekye")  # 初始化密钥
    e = pc.encrypt("testtesttest")  # 加密
    d = pc.decrypt(e)  # 解密
    print("加密:", e)
    print("解密:", d)
