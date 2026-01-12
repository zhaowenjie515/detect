# 铝罐表面印刷缺陷检测系统


### 项目结构
``` bash
pyside6_app/                   # 项目根目录
├── app/                       # 主应用包
│   ├── __init__.py            # 包初始化
│   ├── main.py                # 程序入口（启动QApplication）
│   ├── config/                # 配置文件
│   │   ├── settings.json      # 应用配置（如窗口大小、主题）
│   │   └── styles/            # 样式表（QSS）
│   │       ├── dark.qss       # 暗黑主题
│   │       └── light.qss      # 亮色主题
│   ├── constants/             # 业务逻辑控制层
│   ├── controllers/           # 业务逻辑控制层
│   │   ├── main_ctrl.py       # 主窗口控制器
│   │   └── sub_ctrl.py        # 子模块控制器
│   ├── core/                  # 核心服务
│   ├── devices/               # 设备管理
│   │   ├── camera             # 相机组件
│   ├── docs/                  # 文档
│   ├── db/                    # 数据模型层
│   │   ├── database.db        # 数据库文件
│   │   ├── models.py          # 数据抽象（QAbstractItemModel）
│   ├── views/                 # UI 视图层
│   │   ├── ui/                # Qt Designer 生成的 .ui 文件
│   │   │   ├── main_window.ui
│   │   │   └── dialog.ui
│   │   ├── widgets/           # 自定义控件
│   │   │   ├── fancy_button.py
│   │   │   └── chart_widget.py
│   │   └── vvms/              # 主窗口/子窗口
│   │       ├── main_window.py # 主窗口（继承QMainWindow）
│   │       └── dialog.py      # 对话框逻辑
│   ├── resources/             # 静态资源
│   │   └── font/              # 字体
│   │   └── net/               # 神经网络模型
│   │   └── pic/               # 图标、图片等
│   ├── utils/                 # 工具类
│   │   ├── style_loader.py    # 动态加载QSS
│   │   └── translator.py      # 多语言支持
│   └── net/                   # 神经网络
├── logs/                      # 日志
├── requirements.txt           # Python依赖
└── README.md                  # 项目说明
```

### 使用方法

#### 1. 安装依赖

```shell
python 3.10
```

- env

```bash
pip install -r requirements.txt
```

- torch

```shell
pip install torch==2.7.0+cu118 torchvision==0.22.0+cu118 torchaudio==2.7.0+cu118 -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple --extra-index-url https://download.pytorch.org/whl/cu118
```

- Anomalib

```shell
# 开启检测服务A异常时，可能是预训练模型文件路径改变导致，按照下面的指令在powershell中重新生成pytorch_model.bin文件

New-Item -ItemType SymbolicLink -Path "C:\Program Files\yjlg_a08_sl9\hf_cache\hub\models--timm--wide_resnet101_2.tv_in1k\snapshots\bc795a74ee598c070c08c538e99c6be1244d1cf0\pytorch_model.bin" -Target "C:\Program Files\yjlg_a08_sl9\hf_cache\hub\models--timm--wide_resnet101_2.tv_in1k\blobs\187e20505a2a0f6d7597fcbc64cb43a36905d2abec9f8822612c36d963357046"
```

#### 2. 运行

```bash
python app/main.py
```
