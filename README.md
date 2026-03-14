# 英汉互译接口

这是一个基于Python Flask的英汉互译接口，支持接入多种AI翻译服务。

## 功能特性

- 支持多种AI翻译服务：OpenAI、百度翻译、谷歌翻译
- RESTful API接口
- 自动语言检测
- 简单易用的配置方式

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

根据选择的翻译服务，可能需要安装额外的依赖：

- OpenAI：`pip install openai`
- 百度翻译：`pip install baidu-aip`
- 谷歌翻译：`pip install googletrans==4.0.0rc1`

### 2. 配置环境变量

复制 `.env.example` 文件为 `.env`，并填写相应的API密钥：

```bash
cp .env.example .env
```

编辑 `.env` 文件，设置翻译服务和API密钥。

### 3. 启动服务

```bash
python app.py
```

服务默认运行在 `http://localhost:5000`。

## API使用

### 翻译接口

**URL**: `/translate`
**方法**: POST
**请求体**: JSON

```json
{
  "text": "Hello world",
  "source_lang": "en",  // 可选，默认为auto
  "target_lang": "zh"   // 可选，默认为en
}
```

**响应**:

```json
{
  "translated_text": "你好世界"
}
```

### 健康检查

**URL**: `/health`
**方法**: GET

**响应**:

```json
{
  "status": "healthy"
}
```

## 配置说明

### 环境变量

- `TRANSLATION_SERVICE`: 翻译服务类型，可选值：`openai`、`baidu`、`google`
- `OPENAI_API_KEY`: OpenAI API密钥
- `BAIDU_APP_ID`: 百度翻译API应用ID
- `BAIDU_API_KEY`: 百度翻译API密钥
- `BAIDU_SECRET_KEY`: 百度翻译API密钥

### 示例请求

#### 英译汉

```bash
curl -X POST http://localhost:5000/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "Hello, how are you?", "target_lang": "zh"}'
```

#### 汉译英

```bash
curl -X POST http://localhost:5000/translate \
  -H "Content-Type: application/json" \
  -d '{"text": "你好，你怎么样？", "target_lang": "en"}'
```

## 注意事项

1. 使用OpenAI服务需要申请API密钥
2. 使用百度翻译服务需要在百度开发者平台注册并获取API密钥
3. 谷歌翻译服务可能会受到访问限制
4. 生产环境中建议关闭debug模式

## 项目结构

```
py_translate/
├── app.py              # 主应用文件
├── requirements.txt    # 依赖文件
├── .env.example        # 环境变量示例
└── README.md           # 说明文档
```