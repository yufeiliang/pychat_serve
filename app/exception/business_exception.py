class BusinessException(Exception):
    """
    业务异常
    """

    def __init__(
            self,
            code=500,
            msg="业务异常"
    ):
        self.code = code

        self.msg = msg
