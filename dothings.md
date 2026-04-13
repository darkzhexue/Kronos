# Kronos 项目运行记录

## 环境信息

- Python 3.11.0
- PyTorch 2.2.2+cu121
- GPU: NVIDIA GeForce RTX 4060 Ti
- OS: Windows 11

## 修复内容

### 1. NumPy 版本不兼容

PyTorch 2.2.2 基于 NumPy 1.x 编译，与系统已安装的 NumPy 2.3.2 不兼容，导入 torch 时会报 `_ARRAY_API not found` 错误。

```bash
pip install "numpy<2"
```

降级到 NumPy 1.26.4 解决。

### 2. 安装项目依赖

```bash
pip install -r requirements.txt
```

额外安装了 Web UI 所需的依赖：

```bash
pip install flask flask-cors plotly
```

### 3. HuggingFace 国内镜像

国内无法直接访问 huggingface.co，需要设置镜像环境变量：

```bash
export HF_ENDPOINT=https://hf-mirror.com
```

Windows 下永久设置：系统环境变量中添加 `HF_ENDPOINT=https://hf-mirror.com`。

### 4. 修复 `from_pretrained` 加载问题

huggingface_hub 0.33.1 的 `PyTorchModelHubMixin.from_pretrained` 未能正确读取 `config.json` 并传递给模型 `__init__`，导致报错：

```
TypeError: KronosTokenizer.__init__() missing 16 required positional arguments
```

在 [model/kronos.py](model/kronos.py) 中添加了自定义 `from_pretrained` 实现：

```python
def _load_kronos_from_pretrained(cls, pretrained_model_name_or_path, **kwargs):
    config_path = hf_hub_download(pretrained_model_name_or_path, "config.json")
    with open(config_path) as f:
        config = json.load(f)
    config.update(kwargs)
    instance = cls(**config)
    weights_path = hf_hub_download(pretrained_model_name_or_path, "model.safetensors")
    weights = load_file(weights_path)
    instance.load_state_dict(weights, strict=False)
    return instance
```

并在 `KronosTokenizer` 和 `Kronos` 两个类中分别添加：

```python
@classmethod
def from_pretrained(cls, pretrained_model_name_or_path, **kwargs):
    return _load_kronos_from_pretrained(cls, pretrained_model_name_or_path, **kwargs)
```

### 5. 准备示例数据

项目自带的示例数据 `examples/data/` 目录不存在。将已有的港股数据复制为示例数据：

```bash
mkdir -p data
cp finetune_csv/data/HK_ali_09988_kline_5min_all.csv data/
```

## 运行验证

### 命令行预测

```bash
cd f:/Kronos
HF_ENDPOINT=https://hf-mirror.com python -c "
from model import Kronos, KronosTokenizer, KronosPredictor
import pandas as pd

tokenizer = KronosTokenizer.from_pretrained('NeoQuasar/Kronos-Tokenizer-base')
model = Kronos.from_pretrained('NeoQuasar/Kronos-small')
predictor = KronosPredictor(model, tokenizer, max_context=512)

df = pd.read_csv('finetune_csv/data/HK_ali_09988_kline_5min_all.csv')
df['timestamps'] = pd.to_datetime(df['timestamps'])

x_df = df.loc[:399, ['open', 'high', 'low', 'close', 'volume', 'amount']]
x_timestamp = df.loc[:399, 'timestamps']
y_timestamp = df.loc[400:459, 'timestamps']

pred_df = predictor.predict(df=x_df, x_timestamp=x_timestamp, y_timestamp=y_timestamp, pred_len=60)
print(pred_df.head())
"
```

预测 60 根 5 分钟 K 线，耗时约 1 秒。

### Web UI

```bash
cd f:/Kronos/webui
HF_ENDPOINT=https://hf-mirror.com python app.py
```

浏览器访问 http://localhost:7070。
