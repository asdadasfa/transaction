import requests
import json

# 测试翻译API
def test_translate_api():
    url = 'http://localhost:5000/translate'
    
    # 测试中文翻译为英文
    data = {
        'text': '你好世界',
        'target_lang': 'en'
    }
    
    try:
        response = requests.post(url, json=data)
        print('Status code:', response.status_code)
        print('Response:', response.json())
    except Exception as e:
        print('Error:', str(e))

if __name__ == '__main__':
    test_translate_api()