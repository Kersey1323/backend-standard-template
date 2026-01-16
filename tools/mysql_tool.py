import pandas as pd
import pymysql
import sqlalchemy as sa
from sqlalchemy import create_engine, text, func
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from sqlalchemy.ext.declarative import declarative_base
import os ,sys 

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from globals_vars import logger, GLOBAL_CONFIG

# 创建 ORM 基类
Base = declarative_base()


class MysqlTool:
    """MySQL数据库工具类，提供数据库连接、查询、执行等功能"""

    def __init__(self, host=None, user=None, password=None, database=None, port=3306,
                 use_global_config=True, env=None):
        """
        初始化MySQL工具类

        Args:
            host: 数据库主机地址
            user: 数据库用户名
            password: 数据库密码
            database: 数据库名称
            port: 数据库端口，默认3306
            use_global_config: 是否使用全局配置，默认True
            env: 环境名称 (local, dev, test, prod)，仅当use_global_config=True时有效
        """
        # 优先使用传入的参数
        if host is not None:
            self.host = host
            self.user = user
            self.password = password
            self.database = database
            self.port = port
        # 其次使用全局配置
        elif use_global_config:
            if env:
                # 重新加载指定环境的配置
                GLOBAL_CONFIG.reload_config(env)
            self._load_from_global_config()
        else:
            raise ValueError("必须提供数据库连接参数或使用全局配置")

        self.engine = None
        self.Session = None
        self.session = None
        self.conn = None
        self.create_engine()

    def _load_from_global_config(self):
        """从全局配置加载MySQL配置"""
        mysql_config = GLOBAL_CONFIG.mysql
        if mysql_config is None:
            raise ValueError("全局配置中未找到MySQL配置，请先配置")

        self.host = mysql_config.host
        self.port = mysql_config.port
        self.user = mysql_config.user
        self.password = mysql_config.password
        self.database = mysql_config.database

        logger.info(f"从全局配置加载MySQL配置: {self.host}:{self.port}")

    def create_engine(self):
        """创建SQLAlchemy引擎和Session"""
        try:
            database_url = self.database if self.database else ''

            connection_string = (
                f"mysql+pymysql://{self.user}:{self.password}@"
                f"{self.host}:{self.port}/{database_url}"
                f"?charset=utf8mb4"
            )

            self.engine = create_engine(
                connection_string,
                poolclass=QueuePool,
                pool_size=5,
                max_overflow=10,
                pool_pre_ping=True,  # 自动检测并处理断开的连接
                pool_recycle=3600,   # 1小时后回收连接
                echo=False
            )

            # 创建 Session 工厂
            self.Session = sessionmaker(
                bind=self.engine,
                autocommit=False,
                autoflush=False,
                expire_on_commit=False
            )

            logger.info(f"成功创建MySQL引擎: {self.host}:{self.port}")
            return self.engine

        except Exception as e:
            logger.error(f"创建数据库引擎失败: {str(e)}")
            raise

    def get_session(self) -> Session:
        """
        获取ORM会话

        Returns:
            Session: SQLAlchemy ORM会话对象
        """
        if self.Session is None:
            raise ValueError("Session工厂未初始化")

        if self.session is None:
            self.session = self.Session()

        return self.session

    def close_session(self):
        """关闭当前ORM会话"""
        if self.session:
            try:
                self.session.close()
                logger.info("ORM会话已关闭")
            except Exception as e:
                logger.error(f"关闭ORM会话时出错: {str(e)}")
            finally:
                self.session = None

    def get_connection(self):
        """获取数据库连接"""
        if self.engine is None:
            self.create_engine()

        try:
            self.conn = self.engine.connect()
            return self.conn
        except Exception as e:
            logger.error(f"获取数据库连接失败: {str(e)}")
            raise

    def execute_query(self, query, params=None):
        """
        执行SQL查询并返回结果

        Args:
            query: SQL查询语句
            params: 查询参数（可选）

        Returns:
            pandas.DataFrame: 查询结果
        """
        try:
            data = pd.read_sql(query, con=self.engine, params=params)
            logger.info(f"成功执行查询，返回 {len(data)} 行数据")
            return data
        except Exception as e:
            logger.error(f"执行查询失败: {str(e)}")
            raise

    def execute_sql(self, sql, params=None):
        """
        执行SQL语句（INSERT、UPDATE、DELETE等）

        Args:
            sql: SQL语句
            params: 参数（可选）

        Returns:
            int: 影响的行数
        """
        try:
            with self.engine.begin() as conn:
                result = conn.execute(text(sql), params or {})
                affected_rows = result.rowcount
                logger.info(f"成功执行SQL，影响 {affected_rows} 行")
                return affected_rows
        except Exception as e:
            logger.error(f"执行SQL失败: {str(e)}")
            raise

    def execute_sql_many(self, sql, params_list):
        """
        批量执行SQL语句

        Args:
            sql: SQL语句
            params_list: 参数列表

        Returns:
            int: 总影响行数
        """
        try:
            with self.engine.begin() as conn:
                result = conn.execute(text(sql), params_list)
                affected_rows = result.rowcount
                logger.info(f"批量执行SQL成功，影响 {affected_rows} 行")
                return affected_rows
        except Exception as e:
            logger.error(f"批量执行SQL失败: {str(e)}")
            raise

    def insert_dataframe(self, df, table_name, if_exists='append', index=False):
        """
        将DataFrame数据插入到数据库表

        Args:
            df: pandas DataFrame对象
            table_name: 目标表名
            if_exists: 表存在时的处理方式 ('fail', 'replace', 'append')
            index: 是否写入索引

        Returns:
            int: 插入的行数
        """
        try:
            rows = len(df)
            df.to_sql(
                table_name,
                con=self.engine,
                if_exists=if_exists,
                index=index,
                chunksize=1000
            )
            logger.info(f"成功插入 {rows} 行数据到表 {table_name}")
            return rows
        except Exception as e:
            logger.error(f"插入DataFrame失败: {str(e)}")
            raise

    def get_tables(self):
        """
        获取数据库所有表名

        Returns:
            list: 表名列表
        """
        try:
            if self.database:
                query = f"SHOW TABLES FROM `{self.database}`"
            else:
                query = "SHOW TABLES"

            df = self.execute_query(query)
            tables = df.iloc[:, 0].tolist()
            logger.info(f"获取到 {len(tables)} 个表")
            return tables
        except Exception as e:
            logger.error(f"获取表列表失败: {str(e)}")
            raise

    def get_table_schema(self, table_name):
        """
        获取表结构信息

        Args:
            table_name: 表名

        Returns:
            pandas.DataFrame: 表结构信息
        """
        try:
            if self.database:
                query = f"DESCRIBE `{self.database}`.`{table_name}`"
            else:
                query = f"DESCRIBE `{table_name}`"

            df = self.execute_query(query)
            logger.info(f"成功获取表 {table_name} 的结构")
            return df
        except Exception as e:
            logger.error(f"获取表结构失败: {str(e)}")
            raise

    def test_connection(self):
        """
        测试数据库连接

        Returns:
            bool: 连接成功返回True，否则返回False
        """
        try:
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("数据库连接测试成功")
            return True
        except Exception as e:
            logger.error(f"数据库连接测试失败: {str(e)}")
            return False

    # ==================== ORM 风格的方法 ====================

    def orm_query(self, model):
        """
        创建ORM查询对象

        Args:
            model: ORM模型类

        Returns:
            Query: SQLAlchemy查询对象

        Example:
            query = mysql_tool.orm_query(User)
            users = query.filter(User.age >= 18).all()
        """
        session = self.get_session()
        return session.query(model)

    def orm_get_by_id(self, model, record_id):
        """
        根据ID获取单条记录

        Args:
            model: ORM模型类
            record_id: 记录ID

        Returns:
            ORM对象或None

        Example:
            user = mysql_tool.orm_get_by_id(User, 1)
        """
        session = self.get_session()
        try:
            result = session.query(model).get(record_id)
            logger.info(f"成功获取ID为 {record_id} 的记录")
            return result
        except Exception as e:
            logger.error(f"根据ID获取记录失败: {str(e)}")
            raise

    def orm_get_all(self, model, limit=None, offset=None):
        """
        获取所有记录

        Args:
            model: ORM模型类
            limit: 限制返回数量（可选）
            offset: 偏移量（可选）

        Returns:
            list: ORM对象列表

        Example:
            users = mysql_tool.orm_get_all(User, limit=10)
        """
        session = self.get_session()
        try:
            query = session.query(model)
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)

            results = query.all()
            logger.info(f"成功获取 {len(results)} 条记录")
            return results
        except Exception as e:
            logger.error(f"获取所有记录失败: {str(e)}")
            raise

    def orm_filter(self, model, filters=None, order_by=None, limit=None, offset=None):
        """
        条件过滤查询

        Args:
            model: ORM模型类
            filters: 过滤条件字典，例如 {'status': 'active', 'age': 18}
            order_by: 排序字段，例如 'id' 或 ['-id'] (降序)
            limit: 限制返回数量（可选）
            offset: 偏移量（可选）

        Returns:
            list: ORM对象列表

        Example:
            users = mysql_tool.orm_filter(User, filters={'status': 'active'}, order_by='-id', limit=10)
        """
        session = self.get_session()
        try:
            query = session.query(model)

            # 应用过滤条件
            if filters:
                for key, value in filters.items():
                    column = getattr(model, key)
                    query = query.filter(column == value)

            # 应用排序
            if order_by:
                if isinstance(order_by, str):
                    order_by = [order_by]
                for order in order_by:
                    column = getattr(model, order.lstrip('-'))
                    if order.startswith('-'):
                        query = query.order_by(column.desc())
                    else:
                        query = query.order_by(column.asc())

            # 应用分页
            if offset:
                query = query.offset(offset)
            if limit:
                query = query.limit(limit)

            results = query.all()
            logger.info(f"过滤查询返回 {len(results)} 条记录")
            return results
        except Exception as e:
            logger.error(f"过滤查询失败: {str(e)}")
            raise

    def orm_add(self, instance):
        """
        添加单个对象到数据库

        Args:
            instance: ORM模型实例

        Returns:
            添加的对象实例

        Example:
            user = User(name='张三', age=25)
            mysql_tool.orm_add(user)
            mysql_tool.orm_commit()
        """
        session = self.get_session()
        try:
            session.add(instance)
            logger.info(f"成功添加对象到会话: {instance}")
            return instance
        except Exception as e:
            logger.error(f"添加对象失败: {str(e)}")
            session.rollback()
            raise

    def orm_add_all(self, instances):
        """
        批量添加对象到数据库

        Args:
            instances: ORM模型实例列表

        Returns:
            添加的对象实例列表

        Example:
            users = [User(name='张三', age=25), User(name='李四', age=30)]
            mysql_tool.orm_add_all(users)
            mysql_tool.orm_commit()
        """
        session = self.get_session()
        try:
            session.add_all(instances)
            logger.info(f"成功批量添加 {len(instances)} 个对象到会话")
            return instances
        except Exception as e:
            logger.error(f"批量添加对象失败: {str(e)}")
            session.rollback()
            raise

    def orm_update(self, instance):
        """
        更新对象

        Args:
            instance: ORM模型实例

        Example:
            user = mysql_tool.orm_get_by_id(User, 1)
            user.age = 26
            mysql_tool.orm_update(user)
            mysql_tool.orm_commit()
        """
        session = self.get_session()
        try:
            session.merge(instance)
            logger.info(f"成功更新对象: {instance}")
        except Exception as e:
            logger.error(f"更新对象失败: {str(e)}")
            session.rollback()
            raise

    def orm_delete(self, instance):
        """
        删除对象

        Args:
            instance: ORM模型实例

        Example:
            user = mysql_tool.orm_get_by_id(User, 1)
            mysql_tool.orm_delete(user)
            mysql_tool.orm_commit()
        """
        session = self.get_session()
        try:
            session.delete(instance)
            logger.info(f"成功删除对象: {instance}")
        except Exception as e:
            logger.error(f"删除对象失败: {str(e)}")
            session.rollback()
            raise

    def orm_commit(self):
        """
        提交事务

        Example:
            mysql_tool.orm_commit()
        """
        session = self.get_session()
        try:
            session.commit()
            logger.info("事务提交成功")
        except Exception as e:
            session.rollback()
            logger.error(f"事务提交失败: {str(e)}")
            raise

    def orm_rollback(self):
        """
        回滚事务

        Example:
            mysql_tool.orm_rollback()
        """
        session = self.get_session()
        try:
            session.rollback()
            logger.info("事务回滚成功")
        except Exception as e:
            logger.error(f"事务回滚失败: {str(e)}")
            raise

    def orm_count(self, model, filters=None):
        """
        统计记录数

        Args:
            model: ORM模型类
            filters: 过滤条件字典（可选）

        Returns:
            int: 记录数量

        Example:
            count = mysql_tool.orm_count(User, filters={'status': 'active'})
        """
        session = self.get_session()
        try:
            query = session.query(func.count()).select_from(model)

            if filters:
                for key, value in filters.items():
                    column = getattr(model, key)
                    query = query.filter(column == value)

            count = query.scalar()
            logger.info(f"统计结果: {count} 条记录")
            return count
        except Exception as e:
            logger.error(f"统计记录数失败: {str(e)}")
            raise

    def orm_exists(self, model, filters):
        """
        检查记录是否存在

        Args:
            model: ORM模型类
            filters: 过滤条件字典

        Returns:
            bool: 存在返回True，否则返回False

        Example:
            exists = mysql_tool.orm_exists(User, {'username': 'zhangsan'})
        """
        session = self.get_session()
        try:
            query = session.query(model).filter_by(**filters)
            exists = session.query(query.exists()).scalar()
            logger.info(f"记录存在检查结果: {exists}")
            return exists
        except Exception as e:
            logger.error(f"检查记录存在失败: {str(e)}")
            raise

    def orm_bulk_update_mappings(self, model, mappings):
        """
        批量更新（使用字典映射）

        Args:
            model: ORM模型类
            mappings: 字典列表，例如 [{'id': 1, 'age': 26}, {'id': 2, 'age': 31}]

        Returns:
            int: 更新的行数

        Example:
            mappings = [{'id': 1, 'age': 26}, {'id': 2, 'age': 31}]
            count = mysql_tool.orm_bulk_update_mappings(User, mappings)
        """
        session = self.get_session()
        try:
            session.bulk_update_mappings(model, mappings)
            self.orm_commit()
            logger.info(f"批量更新成功，影响 {len(mappings)} 行")
            return len(mappings)
        except Exception as e:
            session.rollback()
            logger.error(f"批量更新失败: {str(e)}")
            raise

    def orm_bulk_insert_mappings(self, model, mappings):
        """
        批量插入（使用字典映射）

        Args:
            model: ORM模型类
            mappings: 字典列表，例如 [{'name': '张三', 'age': 25}, {'name': '李四', 'age': 30}]

        Returns:
            int: 插入的行数

        Example:
            mappings = [{'name': '张三', 'age': 25}, {'name': '李四', 'age': 30}]
            count = mysql_tool.orm_bulk_insert_mappings(User, mappings)
        """
        session = self.get_session()
        try:
            session.bulk_insert_mappings(model, mappings)
            self.orm_commit()
            logger.info(f"批量插入成功，插入 {len(mappings)} 行")
            return len(mappings)
        except Exception as e:
            session.rollback()
            logger.error(f"批量插入失败: {str(e)}")
            raise

    def orm_to_dataframe(self, orm_objects):
        """
        将ORM对象列表转换为DataFrame

        Args:
            orm_objects: ORM对象列表

        Returns:
            pandas.DataFrame

        Example:
            users = mysql_tool.orm_get_all(User)
            df = mysql_tool.orm_to_dataframe(users)
        """
        try:
            if not orm_objects:
                return pd.DataFrame()

            # 获取对象的所有列名
            columns = [c.key for c in orm_objects[0].__table__.columns]

            # 转换为字典列表
            data = []
            for obj in orm_objects:
                data.append({col: getattr(obj, col) for col in columns})

            df = pd.DataFrame(data)
            logger.info(f"成功将 {len(orm_objects)} 个ORM对象转换为DataFrame")
            return df
        except Exception as e:
            logger.error(f"ORM对象转换为DataFrame失败: {str(e)}")
            raise

    def orm_execute_raw_sql(self, sql, params=None):
        """
        执行原生SQL语句（ORM方式）

        Args:
            sql: SQL语句
            params: 参数（可选）

        Returns:
            结果集

        Example:
            results = mysql_tool.orm_execute_raw_sql("SELECT * FROM users WHERE age > :age", {'age': 18})
        """
        session = self.get_session()
        try:
            result = session.execute(text(sql), params or {})
            if result.returns_rows:
                results = result.fetchall()
                logger.info(f"执行原生SQL成功，返回 {len(results)} 行")
                return results
            else:
                logger.info(f"执行原生SQL成功，影响 {result.rowcount} 行")
                return result.rowcount
        except Exception as e:
            logger.error(f"执行原生SQL失败: {str(e)}")
            session.rollback()
            raise

    def close_connection(self):
        """关闭数据库连接、Session和引擎"""
        try:
            # 关闭 ORM 会话
            self.close_session()

            # 关闭原生连接
            if self.conn:
                self.conn.close()
                logger.info("数据库连接已关闭")

            # 释放引擎
            if self.engine:
                self.engine.dispose()
                logger.info("数据库引擎已释放")
        except Exception as e:
            logger.error(f"关闭连接时出错: {str(e)}")

    def __enter__(self):
        """支持with语句的上下文管理器入口"""
        return self

    def __exit__(self, exc_type, _exc_val, _exc_tb):
        """支持with语句的上下文管理器出口"""
        self.close_connection()
        # 如果有异常，继续抛出
        if exc_type is not None:
            return False
        return True


if __name__ == "__main__":
    """
    ORM 方式使用示例
    """
    # ==================== 初始化方式 ====================

    # 方式1: 使用全局配置（推荐）
    print("="*60)
    print("方式1: 使用全局配置（推荐）")
    print("="*60)
    mysql_tool = MysqlTool()  # 自动使用全局配置

    # 方式2: 使用全局配置 + 指定环境
    # mysql_tool = MysqlTool(env='dev')  # 加载 dev 环境的配置

    # 方式3: 手动传入参数（不使用全局配置）
    # mysql_tool = MysqlTool(
    #     host='localhost',
    #     user='root',
    #     password='password',
    #     database='mydb',
    #     port=3306,
    #     use_global_config=False
    # )

    # 方式4: 使用 with 语句（推荐，自动管理资源）
    # with MysqlTool() as mysql_tool:
    #     # 执行数据库操作
    #     pass

    # 测试连接
    if mysql_tool.test_connection():
        print("数据库连接成功！")
        print(f"连接信息: {mysql_tool.host}:{mysql_tool.port}")

    # 显示所有表（使用原生SQL，因为获取表列表没有对应的ORM方法）
    print("\n数据库表列表：")
    try:
        tables = mysql_tool.get_tables()
        for table in tables:
            print(f"  - {table}")
    except Exception as e:
        print(f"  获取表列表失败: {e}")

    # ==================== ORM 方式增删改查示例 ====================
    # 注意: 以下代码需要先定义好 ORM 模型类
    #
    # 示例模型定义:
    # from sqlalchemy import Column, Integer, String
    # from tools.mysql_tool import Base
    #
    # class User(Base):
    #     __tablename__ = 'users'
    #     id = Column(Integer, primary_key=True)
    #     name = Column(String(50))
    #     age = Column(Integer)
    #
    #     def __repr__(self):
    #         return f"<User(id={self.id}, name='{self.name}', age={self.age})>"

    print("\n" + "="*60)
    print("ORM 方式增删改查示例（需要先定义模型类）")
    print("="*60)

    # 1. 查询示例 (Read)
    print("\n1. 查询示例 (Read):")
    print("   # 获取所有用户")
    print("   users = mysql_tool.orm_get_all(User, limit=10)")
    print("   # 根据ID查询")
    print("   user = mysql_tool.orm_get_by_id(User, 1)")
    print("   # 条件过滤查询")
    print("   users = mysql_tool.orm_filter(User, filters={'age': 25}, order_by='-id')")

    # 2. 新增示例 (Create)
    print("\n2. 新增示例 (Create):")
    print("   # 方式1: 添加单个对象")
    print("   new_user = User(name='张三', age=25)")
    print("   mysql_tool.orm_add(new_user)")
    print("   mysql_tool.orm_commit()")
    print("   # 方式2: 批量添加")
    print("   users = [User(name='李四', age=30), User(name='王五', age=28)]")
    print("   mysql_tool.orm_add_all(users)")
    print("   mysql_tool.orm_commit()")
    print("   # 方式3: 批量插入（使用字典）")
    print("   mappings = [{'name': '赵六', 'age': 35}, {'name': '孙七', 'age': 32}]")
    print("   mysql_tool.orm_bulk_insert_mappings(User, mappings)")

    # 3. 更新示例 (Update)
    print("\n3. 更新示例 (Update):")
    print("   # 方式1: 查询后更新")
    print("   user = mysql_tool.orm_get_by_id(User, 1)")
    print("   user.age = 26")
    print("   mysql_tool.orm_commit()")
    print("   # 方式2: 使用merge更新")
    print("   user.name = '张三丰'")
    print("   mysql_tool.orm_update(user)")
    print("   mysql_tool.orm_commit()")
    print("   # 方式3: 批量更新（使用字典）")
    print("   mappings = [{'id': 1, 'age': 27}, {'id': 2, 'age': 31}]")
    print("   mysql_tool.orm_bulk_update_mappings(User, mappings)")

    # 4. 删除示例 (Delete)
    print("\n4. 删除示例 (Delete):")
    print("   user = mysql_tool.orm_get_by_id(User, 1)")
    print("   mysql_tool.orm_delete(user)")
    print("   mysql_tool.orm_commit()")

    # 5. 其他常用操作
    print("\n5. 其他常用操作:")
    print("   # 统计记录数")
    print("   count = mysql_tool.orm_count(User, filters={'age': 25})")
    print("   # 检查记录是否存在")
    print("   exists = mysql_tool.orm_exists(User, {'name': '张三'})")
    print("   # 将ORM对象转换为DataFrame")
    print("   users = mysql_tool.orm_get_all(User)")
    print("   df = mysql_tool.orm_to_dataframe(users)")

    # 6. 复杂查询示例
    print("\n6. 复杂查询示例:")
    print("   # 使用 orm_query 构建复杂查询")
    print("   query = mysql_tool.orm_query(User)")
    print("   results = query.filter(User.age >= 18).filter(User.age <= 30).all()")
    print("   # 执行原生SQL（ORM方式）")
    print("   results = mysql_tool.orm_execute_raw_sql(")
    print("       'SELECT * FROM users WHERE age > :age',")
    print("       {'age': 18}")
    print("   )")

    print("\n" + "="*60)
    print("提示:")
    print("1. 使用 with 语句可以自动管理数据库连接")
    print("2. 全局配置在 globals_vars.py 中管理")
    print("3. 可以通过 env 参数切换不同环境配置")
    print("="*60)

    # 关闭连接
    mysql_tool.close_connection()