# MySQL 工具类使用说明

## 概述

`mysql_tool.py` 是一个基于 SQLAlchemy ORM 的 MySQL 数据库工具类，提供完整的增删改查功能。

**特性：**
- 完全基于 ORM 方式操作数据库
- 支持全局配置管理
- 支持多环境配置切换
- 提供丰富的查询和操作方法
- 自动事务管理
- 连接池管理

## 配置管理

### 1. 全局配置（推荐）

全局配置在 `globals_vars.py` 中管理，会自动加载 `envs/local.ini` 配置文件。

**配置文件位置：** `envs/{env}.ini` (local, dev, test, prod)

**配置文件格式：**
```ini
[MYSQL]
MYSQL_HOST: mariadb.gms.svc.cluster.local
MYSQL_PORT: '3306'
MYSQL_USER: root
MYSQL_PASSWORD: root
MYSQL_DATABASE: your_database_name  # 可选
```

### 2. 初始化方式

#### 方式1：使用全局配置（推荐）

```python
from tools.mysql_tool import MysqlTool

# 自动使用全局配置（envs/local.ini）
mysql_tool = MysqlTool()
```

#### 方式2：使用全局配置 + 指定环境

```python
# 加载 dev 环境的配置（envs/dev.ini）
mysql_tool = MysqlTool(env='dev')
```

#### 方式3：手动传入参数

```python
mysql_tool = MysqlTool(
    host='localhost',
    user='root',
    password='password',
    database='mydb',
    port=3306,
    use_global_config=False
)
```

#### 方式4：使用 with 语句（推荐，自动管理资源）

```python
with MysqlTool() as mysql_tool:
    # 执行数据库操作
    users = mysql_tool.orm_get_all(User)
    # 自动关闭连接
```

## 模型定义

在使用工具类前，需要先定义 ORM 模型：

```python
from sqlalchemy import Column, Integer, String, DateTime
from tools.mysql_tool import Base

class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    age = Column(Integer)
    email = Column(String(100))

    def __repr__(self):
        return f"<User(id={self.id}, name='{self.name}', age={self.age})>"
```

## 增删改查操作

### 1. 查询 (Read)

```python
# 获取所有记录（限制10条）
users = mysql_tool.orm_get_all(User, limit=10)

# 根据ID查询
user = mysql_tool.orm_get_by_id(User, 1)

# 条件过滤查询
users = mysql_tool.orm_filter(
    User,
    filters={'age': 25},  # 过滤条件
    order_by='-id',       # 降序排序
    limit=10,
    offset=0
)

# 复杂查询
query = mysql_tool.orm_query(User)
results = query.filter(User.age >= 18).filter(User.age <= 30).all()

# 统计记录数
count = mysql_tool.orm_count(User, filters={'age': 25})

# 检查记录是否存在
exists = mysql_tool.orm_exists(User, {'name': '张三'})

# 执行原生SQL（ORM方式）
results = mysql_tool.orm_execute_raw_sql(
    "SELECT * FROM users WHERE age > :age",
    {'age': 18}
)
```

### 2. 新增 (Create)

```python
# 方式1：添加单个对象
new_user = User(name='张三', age=25, email='zhangsan@example.com')
mysql_tool.orm_add(new_user)
mysql_tool.orm_commit()

# 方式2：批量添加
users = [
    User(name='李四', age=30, email='lisi@example.com'),
    User(name='王五', age=28, email='wangwu@example.com')
]
mysql_tool.orm_add_all(users)
mysql_tool.orm_commit()

# 方式3：批量插入（使用字典）
mappings = [
    {'name': '赵六', 'age': 35, 'email': 'zhaoliu@example.com'},
    {'name': '孙七', 'age': 32, 'email': 'sunqi@example.com'}
]
mysql_tool.orm_bulk_insert_mappings(User, mappings)
```

### 3. 更新 (Update)

```python
# 方式1：查询后更新
user = mysql_tool.orm_get_by_id(User, 1)
user.age = 26
mysql_tool.orm_commit()

# 方式2：使用 merge 更新
user.name = '张三丰'
mysql_tool.orm_update(user)
mysql_tool.orm_commit()

# 方式3：批量更新（使用字典）
mappings = [
    {'id': 1, 'age': 27},
    {'id': 2, 'age': 31}
]
mysql_tool.orm_bulk_update_mappings(User, mappings)
```

### 4. 删除 (Delete)

```python
# 删除单个对象
user = mysql_tool.orm_get_by_id(User, 1)
mysql_tool.orm_delete(user)
mysql_tool.orm_commit()
```

## 事务管理

```python
# 提交事务
mysql_tool.orm_commit()

# 回滚事务
mysql_tool.orm_rollback()
```

## 数据转换

```python
# 将 ORM 对象转换为 DataFrame
users = mysql_tool.orm_get_all(User)
df = mysql_tool.orm_to_dataframe(users)
```

## 数据库管理

```python
# 测试连接
if mysql_tool.test_connection():
    print("数据库连接成功！")

# 获取所有表名
tables = mysql_tool.get_tables()

# 获取表结构
schema = mysql_tool.get_table_schema('users')
```

## 完整示例

```python
from tools.mysql_tool import MysqlTool, Base
from sqlalchemy import Column, Integer, String

# 定义模型
class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    name = Column(String(50))
    age = Column(Integer)

# 使用工具类
with MysqlTool() as db:
    # 新增
    new_user = User(name='张三', age=25)
    db.orm_add(new_user)
    db.orm_commit()

    # 查询
    users = db.orm_filter(User, filters={'age': 25})
    for user in users:
        print(f"用户: {user.name}, 年龄: {user.age}")

    # 更新
    user.age = 26
    db.orm_commit()

    # 统计
    count = db.orm_count(User)
    print(f"总用户数: {count}")
```

## 环境切换

```python
# 在 globals_vars.py 中修改环境
GLOBAL_CONFIG.reload_config('prod')  # 切换到生产环境

# 或在初始化时指定环境
mysql_tool = MysqlTool(env='dev')
```

## 注意事项

1. **配置文件**：确保 `envs/` 目录下有对应环境的配置文件
2. **模型定义**：使用前需先定义 ORM 模型类
3. **事务提交**：增删改操作后需要调用 `orm_commit()` 提交事务
4. **资源管理**：推荐使用 `with` 语句自动管理连接
5. **全局配置**：全局配置会在模块导入时自动加载

## 依赖安装

```bash
pip install -r requirements.txt
```

主要依赖：
- sqlalchemy==2.0.25
- pymysql==1.1.0
- pandas==2.1.4
- loguru==0.7.2
