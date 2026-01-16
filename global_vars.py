from langfuse import Langfuse
from dotenv import load_dotenv



load_dotenv(".env", override=True)
# 创建全局的 Langfuse 客户端实例
langfuse_client = Langfuse()