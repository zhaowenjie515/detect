import http.client
import json
import threading


def upload_status(client_id: str, action: int, host: str = "118.31.45.5", port: int = 8083):
    try:
        # 创建连接
        conn = http.client.HTTPConnection(host, port)

        # 准备请求数据
        payload = {"client_id": client_id, "action": action}

        headers = {"Content-Type": "application/json"}

        # 发送POST请求
        conn.request("POST", "/server/upload", body=json.dumps(payload), headers=headers)

        # 获取响应
        response = conn.getresponse()
        data = response.read()

        # 打印响应结果
        # print(f"Status: {response.status}")
        # print(f"Response: {data.decode('utf-8')}")

    except Exception as e:
        pass
        # print(f"请求发生错误: {str(e)}")
    finally:
        # 确保连接关闭
        conn.close()


def upload_status_async(client_id: str, action: int, host: str = "118.31.45.5", port: int = 8083):
    thread = threading.Thread(target=upload_status, args=(client_id, action, host, port))
    thread.start()
