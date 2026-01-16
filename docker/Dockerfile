# 使用官方Python运行时作为基础镜像
ARG CI_PROJECT_TITLE
FROM registry.cn-hangzhou.aliyuncs.com/starzz/az:${CI_PROJECT_TITLE}_vendor
env VERSION=__VERSION__
# 复制启动脚本
# dsfasf
# asdfaf
COPY . /app/
WORKDIR /app/
ENTRYPOINT  python main.py
