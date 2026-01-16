# Backend Standard Template

一个企业级Python后端项目标准模板，提供完整的工具类库、多环境配置支持和AI应用监控集成。

## ✨ 特性

- 🗄️ **完整的数据库工具类** - 基于SQLAlchemy ORM的MySQL操作工具
- 🔧 **多环境配置管理** - 支持local/dev/test/prod环境切换
- 📊 **AI应用监控集成** - Langfuse集成，支持方法级监控和追踪
- 🚀 **服务调用工具** - 统一的HTTP请求封装
- 🐳 **Docker容器化支持** - 完整的Docker部署配置
- 📝 **详细文档** - 完善的工具使用说明和示例

## 📁 项目结构

```
backend-standard-template/
├── docker/                    # Docker配置
│   ├── Dockerfile            # 主Dockerfile
│   └── Dockerfile.vendor     # 供应商Dockerfile
├── docs/                     # 文档
│   └── README_MYSQL_TOOL.md # MySQL工具详细文档
├── envs/                     # 环境配置
│   ├── local.ini            # 本地环境配置
│   └── prod.ini             # 生产环境配置（待完善）
├── examples/                 # 示例代码
│   └── langfuse_example.py  # Langfuse使用示例
├── tools/                    # 工具类库
│   ├── mysql_tool.py        # MySQL数据库工具类
│   ├── service_tool.py      # 服务调用工具类
│   └── minio_tool.py        # MinIO工具类（待实现）
├── global_vars.py           # 全局变量和配置
├── define.py                # 常量定义（待完善）
├── main.py                  # 主程序入口（待实现）
├── requirements.txt         # Python依赖（待完善）
└── .env                     # 环境变量配置
```

## 🚀 快速开始

### 环境要求

- Python 3.11+
- MySQL/MariaDB 5.7+
- Docker（可选，用于容器化部署）

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd backend-standard-template
   ```

2. **配置环境变量**
   ```bash
   cp .env.example .env
   # 编辑.env文件，配置Langfuse等服务的密钥
   ```

3. **配置数据库连接**
   编辑 `envs/local.ini` 文件，配置MySQL连接信息：
   ```ini
   [MYSQL-1]
   MYSQL_HOST = localhost
   MYSQL_PORT = 3306
   MYSQL_USER = root
   MYSQL_PASSWORD = your_password
   MYSQL_DB = your_database
   ```

4. **安装Python依赖**
   ```bash
   # 根据项目需要安装依赖
   pip install sqlalchemy==2.0.25 pymysql==1.1.0 pandas==2.1.4 loguru==0.7.2 langfuse requests python-dotenv
   ```

## 📚 核心功能

### 1. MySQL数据库工具类

`mysql_tool.py` 提供完整的ORM数据库操作功能：

```python
from tools.mysql_tool import MysqlTool

# 使用全局配置初始化
mysql_tool = MysqlTool()

# 定义数据模型
from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String(50), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    created_at = Column(DateTime, default=datetime.now)

# 创建表
Base.metadata.create_all(mysql_tool.engine)

# 插入数据
with mysql_tool.get_session() as session:
    user = User(username='john_doe', email='john@example.com')
    session.add(user)
    session.commit()

# 查询数据
with mysql_tool.get_session() as session:
    users = session.query(User).filter(User.username.like('%john%')).all()
    for user in users:
        print(f"ID: {user.id}, Username: {user.username}")

# 更新数据
with mysql_tool.get_session() as session:
    user = session.query(User).filter_by(username='john_doe').first()
    if user:
        user.email = 'new_email@example.com'
        session.commit()

# 删除数据
with mysql_tool.get_session() as session:
    user = session.query(User).filter_by(username='john_doe').first()
    if user:
        session.delete(user)
        session.commit()
```

### 2. 服务调用工具类

`service_tool.py` 提供统一的HTTP请求封装：

```python
from tools.service_tool import ServiceTool

# GET请求示例
service = ServiceTool(
    url="https://api.example.com",
    router="/users",
    method="GET",
    params={"page": 1, "limit": 10}
)
response = service.process()

# POST请求示例
service = ServiceTool(
    url="https://api.example.com",
    router="/users/create",
    method="POST",
    json={"username": "john", "email": "john@example.com"},
    headers={"Authorization": "Bearer your_token"}
)
response = service.process()
```

### 3. AI应用监控（Langfuse集成）

`global_vars.py` 和 `examples/langfuse_example.py` 提供AI应用监控功能：

```python
from langfuse import observe
from global_vars import langfuse_client

class DataProcessor:
    def __init__(self):
        self.session_id = "session_123"
        self.user_id = "user_456"

    @observe()
    def process_data(self, data):
        # 更新当前追踪信息
        langfuse_client.update_current_trace(
            session_id=self.session_id,
            user_id=self.user_id,
            tags=["data_processing", "batch"]
        )

        # 处理逻辑
        result = self._transform_data(data)
        return result

    @observe()
    def _transform_data(self, data):
        # 内部方法也会被监控
        return data.upper()

# 使用示例
processor = DataProcessor()
result = processor.process_data("hello world")
```

## ⚙️ 配置管理

### 多环境支持

项目支持多种环境配置，配置文件位于 `envs/` 目录：

- `local.ini` - 本地开发环境
- `dev.ini` - 开发环境（待创建）
- `test.ini` - 测试环境（待创建）
- `prod.ini` - 生产环境（待完善）

### 环境切换

```python
from tools.mysql_tool import MysqlTool

# 使用本地环境配置（默认）
mysql_local = MysqlTool()

# 使用开发环境配置
mysql_dev = MysqlTool(env='dev')

# 使用生产环境配置
mysql_prod = MysqlTool(env='prod')
```

### 配置文件格式

```ini
[MYSQL-1]
MYSQL_HOST = localhost
MYSQL_PORT = 3306
MYSQL_USER = root
MYSQL_PASSWORD = password
MYSQL_DB = mydatabase

[MINIO]
MINIO_ENDPOINT = localhost
MINIO_PORT = 9000
MINIO_ACCESS_KEY = minioadmin
MINIO_SECRET_KEY = minioadmin

[LANGFUSE]
LANGFUSE_SECRET_KEY = "your_secret_key"
LANGFUSE_PUBLIC_KEY = "your_public_key"
LANGFUSE_HOST = "https://langfuse.example.com"
LAUGFUSE_PROJECT_NAME = "your_project"

[REDIS]
REDIS_HOST = localhost
REDIS_PORT = 6379
REDIS_DB = 0
```

## 🐳 Docker部署

### 构建镜像

```bash
# 构建基础镜像
docker build -f docker/Dockerfile.vendor -t backend-vendor .

# 构建应用镜像
docker build -f docker/Dockerfile -t backend-app .
```

### 运行容器

```bash
docker run -d \
  --name backend-app \
  -p 8000:8000 \
  -v $(pwd)/envs:/app/envs \
  -v $(pwd)/.env:/app/.env \
  backend-app
```

## 🔧 开发指南

### 项目初始化

1. **创建虚拟环境**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   # 或
   venv\Scripts\activate  # Windows
   ```

2. **安装开发依赖**
   ```bash
   pip install -r requirements-dev.txt  # 待创建
   ```

3. **配置开发环境**
   ```bash
   cp envs/local.ini.example envs/local.ini
   cp .env.example .env
   ```

### 代码规范

- 使用 **PEP 8** 代码风格
- 函数和类需要添加文档字符串
- 使用类型注解（Python 3.5+）
- 关键功能需要添加单元测试

### 测试

```bash
# 运行单元测试（待实现）
pytest tests/

# 运行代码检查
flake8 tools/
mypy tools/
```

## 📖 详细文档

- [MySQL工具类详细文档](./docs/README_MYSQL_TOOL.md) - 完整的MySQL工具使用说明
- [Langfuse集成指南](./examples/langfuse_example.py) - AI应用监控示例

## 🚧 待完善功能

- [ ] 完善 `requirements.txt` 依赖文件
- [ ] 实现 `main.py` 主程序逻辑
- [ ] 完成 `minio_tool.py` MinIO工具类
- [ ] 完善生产环境配置 `envs/prod.ini`
- [ ] 添加单元测试
- [ ] 实现Redis工具类
- [ ] 添加API文档生成

## 🤝 贡献指南

1. Fork 项目
2. 创建功能分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 开启 Pull Request

## 📄 许可证

本项目采用 MIT 许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系方式

如有问题或建议，请通过以下方式联系：

- 提交 [Issue](https://github.com/your-repo/issues)
- 发送邮件至：492700414@qq.com.com

---

**提示**: 这是一个企业级后端项目模板，适合作为新项目的起点。请根据实际需求调整配置和功能。