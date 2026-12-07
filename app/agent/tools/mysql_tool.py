from langchain.tools import tool


@tool
def query_user_count():

    """
    查询用户数量
    """

    return "当前用户数量为 1024"