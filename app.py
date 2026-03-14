from flask import Flask, request, jsonify
import os
import requests

# 加载环境变量
from dotenv import load_dotenv
load_dotenv()

app = Flask(__name__)

# 配置信息
app.config['TRANSLATION_SERVICE'] = os.environ.get('TRANSLATION_SERVICE', 'openai')  # 默认使用OpenAI
app.config['OPENAI_API_KEY'] = os.environ.get('OPENAI_API_KEY', '')
app.config['DASHSCOPE_API_KEY'] = os.environ.get('DASHSCOPE_API_KEY', '')
app.config['BAIDU_APP_ID'] = os.environ.get('BAIDU_APP_ID', '')
app.config['BAIDU_API_KEY'] = os.environ.get('BAIDU_API_KEY', '')
app.config['BAIDU_SECRET_KEY'] = os.environ.get('BAIDU_SECRET_KEY', '')

class TranslationService:
    def translate(self, text, source_lang, target_lang):
        pass

class OpenAITranslation(TranslationService):
    def translate(self, text, source_lang, target_lang):
        if not app.config['OPENAI_API_KEY']:
            return {'error': 'OpenAI API key not configured'}
        
        url = 'https://api.openai.com/v1/chat/completions'
        headers = {
            'Authorization': f'Bearer {app.config["OPENAI_API_KEY"]}',
            'Content-Type': 'application/json'
        }
        data = {
            'model': 'gpt-3.5-turbo',
            'messages': [
                {
                    'role': 'system',
                    'content': f'You are a translator. Translate the following text from {source_lang} to {target_lang}. Also extract the top 3 keywords from the original text.'
                },
                {
                    'role': 'user',
                    'content': text
                }
            ],
            'temperature': 0.3
        }
        
        try:
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            content = result['choices'][0]['message']['content'].strip()
            
            # 解析响应内容，提取翻译和关键词
            # 假设响应格式为：翻译内容\n\nKeywords: 关键词1, 关键词2, 关键词3
            parts = content.split('\n\nKeywords: ')
            if len(parts) == 2:
                translated_text = parts[0].strip()
                keywords = [kw.strip() for kw in parts[1].split(',')[:3]]
            else:
                # 如果格式不符合预期，只返回翻译
                translated_text = content
                keywords = []
            
            return {'translation': translated_text, 'keywords': keywords}
        except Exception as e:
            return {'error': str(e)}

class BaiduTranslation(TranslationService):
    def translate(self, text, source_lang, target_lang):
        if not all([app.config['BAIDU_APP_ID'], app.config['BAIDU_API_KEY'], app.config['BAIDU_SECRET_KEY']]):
            return {'error': 'Baidu API credentials not configured'}
        
        # 百度翻译API的语言代码映射
        lang_map = {
            'en': 'en',
            'zh': 'zh'
        }
        
        from_lang = lang_map.get(source_lang, 'auto')
        to_lang = lang_map.get(target_lang, 'en')
        
        # 生成签名等逻辑（简化版）
        # 实际使用时需要按照百度API文档实现完整的签名生成
        url = 'https://fanyi-api.baidu.com/api/trans/vip/translate'
        params = {
            'q': text,
            'from': from_lang,
            'to': to_lang,
            'appid': app.config['BAIDU_APP_ID'],
            'salt': '123456',
            'sign': 'placeholder'  # 实际使用时需要计算签名
        }
        
        try:
            response = requests.get(url, params=params)
            response.raise_for_status()
            result = response.json()
            if 'trans_result' in result:
                translated_text = result['trans_result'][0]['dst']
                # 简单提取关键词（实际项目中可能需要更复杂的算法）
                keywords = text.split()[:3] if from_lang == 'en' else text.split('，')[:3]
                return {'translation': translated_text, 'keywords': keywords}
            return {'error': 'Translation failed'}
        except Exception as e:
            return {'error': str(e)}

class GoogleTranslation(TranslationService):
    def translate(self, text, source_lang, target_lang):
        try:
            from googletrans import Translator
            translator = Translator()
            result = translator.translate(text, src=source_lang, dest=target_lang)
            # 简单提取关键词（实际项目中可能需要更复杂的算法）
            keywords = text.split()[:3] if source_lang == 'en' else text.split('，')[:3]
            return {'translation': result.text, 'keywords': keywords}
        except Exception as e:
            return {'error': str(e)}

class QwenTranslation(TranslationService):
    def translate(self, text, source_lang, target_lang):
        if not app.config['DASHSCOPE_API_KEY']:
            return {'error': 'DashScope API key not configured'}
        
        try:
            # 使用正确的通义千问API端点和格式
            url = "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions"
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {app.config['DASHSCOPE_API_KEY']}"
            }
            data = {
                "model": "qwen3.5-plus",
                "messages": [
                    {
                        "role": "system",
                        "content": f"You are a translator. Translate the following text from {source_lang} to {target_lang}. Also extract the top 3 keywords from the original text."
                    },
                    {
                        "role": "user",
                        "content": text
                    }
                ],
                "temperature": 0.7,
                "max_tokens": 2048
            }
            
            response = requests.post(url, headers=headers, json=data)
            response.raise_for_status()
            result = response.json()
            
            if 'choices' in result and len(result['choices']) > 0:
                content = result['choices'][0]['message']['content'].strip()
                
                # 解析响应内容，提取翻译和关键词
                # 处理通义千问返回的不同格式
                translated_text = content
                keywords = []
                
                # 去除Markdown格式标记
                content_clean = content.replace('**', '').strip()
                
                # 尝试不同的解析策略
                # 策略1: 查找明确的翻译和关键词标记
                if 'Translation:' in content_clean:
                    # 提取翻译部分
                    parts = content_clean.split('Translation:')
                    if len(parts) > 1:
                        translation_part = parts[1].split('Keywords:')[0].strip() if 'Keywords:' in parts[1] else parts[1].strip()
                        translated_text = translation_part
                        
                        # 提取关键词部分
                        if 'Keywords:' in content_clean:
                            keywords_part = content_clean.split('Keywords:')[1].strip()
                            # 按逗号分割关键词
                            keywords = [kw.strip() for kw in keywords_part.split('，')[:3]]
                # 策略2: 简单处理，取第一行作为翻译，尝试提取关键词
                else:
                    lines = content_clean.split('\n')
                    if lines:
                        # 找到第一个非空行作为翻译
                        for line in lines:
                            line = line.strip()
                            if line:
                                translated_text = line
                                break
                        
                        # 尝试从后续行提取关键词
                        for line in lines:
                            line = line.strip()
                            if line and (line.startswith('1.') or line.startswith('2.') or line.startswith('3.')):
                                # 提取关键词，去掉括号中的解释
                                keyword = line.split('.', 1)[1].strip()
                                if '(' in keyword:
                                    keyword = keyword.split('(')[0].strip()
                                if keyword:
                                    keywords.append(keyword)
                            # 也处理逗号分隔的关键词列表
                            elif line and '，' in line and not line.startswith('('):
                                line_keywords = [kw.strip() for kw in line.split('，')]
                                for kw in line_keywords:
                                    if kw and not kw.startswith('('):
                                        keywords.append(kw)
                                        if len(keywords) >= 3:
                                            break
                            if len(keywords) >= 3:
                                break
                
                # 最多取3个关键词
                keywords = keywords[:3]
                
                return {'translation': translated_text, 'keywords': keywords}
            else:
                return {'error': 'Invalid response from Qwen API'}
        except Exception as e:
            import traceback
            error_message = str(e)
            error_traceback = traceback.format_exc()
            print(f"QwenTranslation error: {error_message}")
            print(f"Traceback: {error_traceback}")
            return {'error': f'{error_message}. Please check server logs for details.'}

# 服务工厂
def get_translation_service():
    service = app.config['TRANSLATION_SERVICE']
    if service == 'baidu':
        return BaiduTranslation()
    elif service == 'google':
        return GoogleTranslation()
    elif service == 'qwen':
        return QwenTranslation()
    else:
        return OpenAITranslation()

@app.route('/translate', methods=['POST'])
def translate():
    data = request.json
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    text = data.get('text')
    source_lang = data.get('source_lang', 'auto')
    target_lang = data.get('target_lang', 'en')
    
    if not text:
        return jsonify({'error': 'Text is required'}), 400
    
    translator = get_translation_service()
    result = translator.translate(text, source_lang, target_lang)
    
    if 'error' in result:
        # 返回400错误而不是500，因为这通常是配置问题
        return jsonify(result), 400
    
    return jsonify(result)

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

@app.route('/')
def home():
    return app.send_static_file('index.html')

if __name__ == '__main__':
    import os
    # 确保静态文件目录存在
    static_dir = os.path.join(os.path.dirname(__file__), 'static')
    if not os.path.exists(static_dir):
        os.makedirs(static_dir)
    # 复制index.html到static目录
    import shutil
    html_file = os.path.join(os.path.dirname(__file__), 'index.html')
    static_html = os.path.join(static_dir, 'index.html')
    if os.path.exists(html_file):
        shutil.copy(html_file, static_html)
    app.run(host='0.0.0.0', port=5000, debug=True)