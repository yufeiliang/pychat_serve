FROM ubuntu:latest
LABEL authors="yufei"

ENTRYPOINT ["top", "-b"]